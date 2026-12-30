# Can you rebuild five missing option quotes without seeing the answers?

Your pricing feed drops five rows while the other quotes remain available. A vendor wants to fill the holes with machine learning. Before agreeing to a pilot, build the exact data the model would see at the moment of failure. In Workshop 04 you’ll test whether it can beat a simpler repair.

## Read a real quote

Suppose a stock ends at USD 250. A contract giving you the right to buy at 235 lets you buy for 15 less than the stock is worth. At a stock price of 230 you can walk away. The right is a **call option**. The agreed purchase price is the **strike**. The last day of the contract is the **expiry**. What the right costs today is its **premium**.

You’ll use a historical [Cboe DataShop sample](https://datashop.cboe.com/option-eod-summary). The file contains 21 TSLA calls from 15:45 US Eastern on 25 August 2023, all expiring 15 September. Each strike is five dollars above the previous one. The stock itself was quoted at 238.32 to 238.34. We use the midpoint of 238.33 as the current stock price, or **spot**. All quotes here are USD per share.

For the 235 call, buyers offered 12.15 and sellers asked 12.25. The **bid–ask spread** was 12.25 − 12.15 = 0.10. Halfway between them is 12.20, the **midpoint**. It gives us a reference to test against. A trade at that price is never guaranteed.

**Your assignment** is to recover missing midpoints in this snapshot. Predicting tomorrow’s price would require a history of earlier snapshots and a later test period.

## Separate the inputs from the answer key

`case` reads the supplied CSV. A pandas `DataFrame` gives us named columns, one row per contract. CSV values arrive as strings. Convert the four numeric columns before using them. A comparison of text can put “9” above “12”.

```python
import pandas as pd
from pilot import case

numeric = {"strike": float, "spot": float, "bid": float, "ask": float}
chain = pd.DataFrame(case("tsla-calls.csv")).astype(numeric)
hidden = [205, 225, 240, 255, 275]
missing = chain.strike.isin(hidden)
visible = chain.loc[~missing].copy()
requests = chain.loc[missing, ["quote_date", "expiry", "strike", "spot"]].copy()
print(visible.head(4).to_string(index=False))
print("Requests sent to the model")
print(requests.to_string(index=False))
```

`isin` produces a yes/no answer per row. `~missing` flips those answers. `.loc` selects rows and columns. Reading only the allowed columns makes it harder for the answer to slip into your model. A strike and expiry can identify a contract in this single-stock, single-date extract. They would be insufficient in a file containing several stocks or quote times.

### Repair a feed check

A replayed message can duplicate a contract. A bad join can also pair a bid of 12.25 with a lower ask of 12.15. This is a **crossed quote**. In this experiment both cases should stop the batch. Investigate the source before deciding whether a repeated row can be discarded.

**Write the check.** Return one Python Boolean. Use `frame.duplicated(keys).any()` to find any repeated contract, `.notna().all()` to require complete values, and `.le` for elementwise “less than or equal”. Require positive bids. A zero spread is allowed. Add a test for an empty batch.

```python
keys = ["quote_date", "expiry", "strike"]

def usable(frame):
    return True  # Replace with your feed checks.

corrupt = visible.copy()
corrupt.loc[corrupt.index[2], "ask"] = 0.01
tests = {
    "original": (visible, True),
    "repeated": (pd.concat([visible, visible.iloc[:1]]), False),
    "crossed": (corrupt, False),
    "missing bid": (visible.assign(bid=float("nan")), False),
    "empty": (visible.iloc[:0], False),
    "locked": (visible.assign(ask=visible.bid), True),
}
failed = [name for name, (sample, answer) in tests.items() if usable(sample) != answer]
print("Check these cases" if failed else "Checks passed", failed)
```

<details><summary>Repair the check before looking at any model score</summary>
<pre>def usable(frame):
    complete = frame[list(numeric) + ["quote_date", "expiry"]].notna().all().all()
    unique = not frame.duplicated(keys).any()
    sane = (frame.bid.gt(0) &amp; frame.bid.le(frame.ask)).all()
    return bool(not frame.empty and complete and unique and sane)</pre>
<p>The first <code>all()</code> checks each column and the second combines the column results. An empty table can pass a test that simply says “no row is bad”. Check it explicitly. Try deleting the spot value on just one row.</p>
</details>

## Which information can you engineer safely?

Imagine importing the same option on a day when spot is 260. The strike 235 would then be 25 below spot. Today it is only 3.33 below. A difference or a ratio can make the relationship more visible. Turning available inputs into a useful representation is **feature engineering**.

| Candidate | What it tells you | Available during this outage? |
|---|---|---|
| Strike minus spot | Distance above or below the stock price | Yes |
| Strike divided by spot | Relative distance across stock price levels | Yes |
| Days to expiry | How long the price can move | Yes, constant in this file |
| Spread of the missing quote | Cost of crossing that particular market | No, both sides disappeared |
| Implied volatility fitted to that quote | What volatility would reproduce the price | No, fitting it already used the price |

A **feature** is an input. The **target** is the number you want to estimate. Using any part of the missing quote, even through another calculation, lets the answer leak into the inputs. This is **target leakage**. A leaked model can look excellent offline and be impossible to run during the outage.

```python
def features(frame):
    return pd.DataFrame({
        "strike": frame.strike,
        "gap": frame.strike - frame.spot,
        "ratio": frame.strike / frame.spot,
        "days": (pd.to_datetime(frame.expiry) - pd.to_datetime(frame.quote_date)).dt.days,
    })

X = features(visible)
y = (visible.bid + visible.ask) / 2
print(features(requests).round(3))
print(X.assign(mid=y).corr().round(3))
```

### When should you remove a correlated feature?

Look for three different patterns. The days column is constant, so there is no variation to compare. The blank correlation is undefined. Strike and gap differ by the same 238.33 on every row. With a fitted starting value, a straight-line model can move weight between those columns without changing the predictions. The coefficient on either one becomes hard to explain. The midpoint moves in the opposite direction to the strike. That relationship is exactly what we hope to learn.

Keep a single gap column for this first fit. When two inputs almost duplicate each other, compare performance with and without one on held-aside data. Try shrinking the weights if the predictions are unstable. A tree can often use either copy, but its reported importance can be split between them. Workshop 06 tests this with alerts. **High correlation alone is insufficient reason to delete an input.**

## Could two feeds agree perfectly and still disagree on every price?

Suppose feed A says 3, 5 and 8. Feed B says 4, 6 and 9. Both move by exactly the same amounts even though every quote is off by a dollar. Pick the comparison that answers the business question.

| Question | Measure | What the example tells you |
|---|---|---|
| Do their changes line up in a straight line? | Pearson correlation | 1, perfect alignment after subtracting each mean |
| Do they put the rows in the same order? | Spearman rank correlation | 1, the ranks agree even if the steps change |
| How different are their centred shapes? | [Correlation distance](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.correlation.html), 1 minus Pearson correlation | 0, it ignores the level shift |
| How far apart are the actual prices? | Euclidean distance | √(1² + 1² + 1²) ≈ 1.73 dollars across the three rows |

<details><summary>Why does the extra dollar disappear from correlation?</summary>
<p>The first feed averages 16 ÷ 3. The second averages 19 ÷ 3, exactly one more. Subtract each feed’s own mean. The first entries become 3 − 16/3 and 4 − 19/3, both −7/3. The next two are −1/3 and 8/3 in both feeds. The price error disappeared when we centred the numbers.</p>
<p>Pearson compares these centred lists by multiplying matching entries, adding the products and dividing by the product of the two list lengths. Here “length” means the square root of the sum of squares. The centred lists are identical, so the numerator and denominator are the same, giving 1. Spearman first replaces each list with the ranks 1, 2, 3, then runs the same comparison. It would still give 1 if the last quote in B jumped from 9 to 90. Which check would you put on an invoice?</p>
</details>

**Test this on the data.** A vendor's test feed scales all observed quotes and adds a fixed amount. Would correlation detect that? Compare that result with the relationship between strike and premium. Then change one quote dramatically and see which measures move. Use the same row order for every comparison.

```python
from scipy.stats import pearsonr, spearmanr
from scipy.spatial.distance import correlation, euclidean

def compare(left, right):
    return {"Pearson": float(pearsonr(left, right).statistic),
            "Spearman": float(spearmanr(left, right).statistic),
            "shape distance": float(correlation(left, right)),
            "Euclidean": float(euclidean(left, right))}

vendor = y * 1.05 + .50
comparison = pd.DataFrame({
    "actual vs vendor": compare(y, vendor),
    "strike vs premium": compare(X.strike, y),
    "one corrupted quote": compare(y, vendor.mask(visible.strike.eq(235), 100)),
})
print(comparison.round(4))
metrics = dict(feed_checked=not failed, visible_contracts=len(visible), withheld=len(requests),
               strike_pearson=round(comparison.loc["Pearson", "strike vs premium"], 4),
               strike_spearman=round(comparison.loc["Spearman", "strike vs premium"], 4))
```

<details><summary>Why do the two correlations disagree on the shape of this chain?</summary>
<p>Every higher strike here has a lower midpoint. Spearman gives −1 because it compares ranks. The dollar drops become smaller as strikes rise, so one straight line misses the bend. Pearson is about −0.946. In SciPy, correlation distance is about 1.946 for this strongly opposite relationship. If you are screening for redundant features, check strong negative correlations too.</p>
<p>Euclidean distance depends on scale and the number of rows. Comparing dollars with cents would overwhelm it. For features measured in different units, learn any scaling from the training rows only. Neither a strong correlation nor a small distance tells you what caused a change.</p>
</details>

**Decision note.** Your CTO wants to accept any vendor feed with correlation above 0.99. Show a counterexample from your table. Name a price check and a data-quality check that you would require instead.

**Move on when** your check rejects a bad join, your feature function accepts a request with no quote, and you can defend which fields to keep. Workshop 04 uses that same outage to compare models.

**Mental model.** Decide what will be visible when the model runs. Correlation can reveal shared movement even when the dollar errors make a feed unusable.
