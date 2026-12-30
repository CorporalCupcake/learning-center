# Can one option quote explain the next strike?

A pricing team says its model matches a TSLA option to six decimal places. Then you discover the team used that very quote to set the model’s last input. You have one meeting to show what the match proves. **Fit the 240 call. Keep the 245 quote aside for a real test.**

## Read the contract before the price

Imagine TSLA finishes at USD 243. The right to buy one share at 240 is worth 3 at expiry. The right to buy at 245 is worth zero because buying at 243 is cheaper. This right is a **call option**. The agreed purchase price is the **strike**. Today’s option price is the **premium**, paid while the outcome is still uncertain. Work in USD per share throughout.

Use the 15:45 US Eastern snapshot on 25 August 2023 from the [Cboe DataShop Option EOD Summary sample](https://datashop.cboe.com/option-eod-summary). The calls expire on 15 September. The stock midpoint, called **spot** here, is 238.33. A displayed bid is what a buyer offers and an ask is what a seller requests. The midpoint is a useful reference. No one promises to trade there.

```python
from pilot import case
import pandas as pd

quotes = pd.DataFrame(case("tsla-calls.csv")).astype(
    {"strike": float, "bid": float, "ask": float, "spot": float})
assert quotes[["quote_date", "expiry", "spot"]].drop_duplicates().shape[0] == 1
assert ((quotes.bid > 0) & (quotes.ask >= quotes.bid)).all()
quotes = quotes.set_index("strike").sort_index()
assert quotes.index.is_unique, "Expected one quote per strike."
quotes["mid"] = (quotes.bid + quotes.ask) / 2
anchor, target = 240, 245
row = quotes.loc[anchor]
spot = float(row.spot)
days = (pd.Timestamp(row.expiry) - pd.Timestamp(row.quote_date)).days
print("Days left", days, "· spot", spot)
print(quotes.loc[[anchor], ["bid", "mid", "ask"]])
```

## Turn a pricing model around

The 240 call costs roughly 9.575 even though buying the share at 240 today makes little sense. Why? If the stock falls, the holder can walk away. If it rises far enough, the holder benefits. More uncertainty increases the value of this choice in the model below.

We assume exercise at expiry only, no dividends, a constant illustrative 5% annual rate compounded continuously and 21 calendar days out of 365. The [Black–Scholes model](https://www.columbia.edu/~mh2078/FoundationsFE/BlackScholes.pdf) also assumes a constant annualised standard deviation of log returns, called **volatility**. A log return is the natural logarithm of the ratio of ending price to starting price. Standard deviation measures how widely the returns spread around their average. A volatility of 40% means a typical spread of about 40% × √(21 ÷ 365) ≈ 9.6% in log returns over this interval. That describes uncertainty under this model. It gives no direction for the next price move.

If USD 1 today grows to about 1.00288 at expiry, the amount needed today to receive USD 1 then is 1 ÷ 1.00288 ≈ 0.99713. That multiplier is the **discount factor**. In the code, `exp` applies continuous growth over the fraction of a year in `years`. The minus sign reverses that growth. Dividing spot by that factor gives the model’s forward price for delivery at expiry. The function below provides the pricing formula. Use it as a tool. **Predict** whether 40% and 50% put the observed premium between them.

```python
from math import exp, log, sqrt
from scipy.stats import norm

years = days / 365
rate = 0.05
discount = exp(-rate * years)
forward = spot / discount

def call(strike, vol):
    width = vol * sqrt(years)
    d2 = log(forward / strike) / width - width / 2
    d1 = d2 + width
    return float(spot * norm.cdf(d1) - strike * discount * norm.cdf(d2))

for trial in (0.40, 0.50):
    print(f"Volatility {trial:.0%} · price {call(anchor, trial):.3f} · target {row.mid:.3f}")
```

<details><summary>What do d1, d2 and the two weights mean?</summary>
<p>Think of the call as receiving a share and paying the strike only when the share finishes above the strike. The natural logarithm of forward divided by strike measures their relative distance. Divide by the return spread to express it in units of uncertainty. The model’s log-price adjustment subtracts half the spread to give d2.</p>
<p>The normal cumulative distribution function, norm.cdf, converts that distance to a weight between zero and one. At d2 this is the chance of exercise under the model’s pricing probabilities. The stock received is worth more in high-price outcomes, so its weight uses d1, one spread higher. Subtract the weighted cost of the strike from the weighted stock value.</p>
</details>

<details><summary>Walk through the 40% trial one line at a time</summary>
<ol>
<li>For 21 days, <code>years</code> is 21 ÷ 365 ≈ 0.05753. The discount factor is about 0.99713. The forward price is 238.33 ÷ 0.99713 ≈ 239.02.</li>
<li>Multiply 0.40 by √0.05753. The result, <code>width</code>, is about 0.09595. Under this model the variance grows in proportion to time. Its square root, the standard deviation, therefore grows with the square root of time.</li>
<li>The natural log of the ratio <code>forward / 240</code> is about −0.004106. Divide that by 0.09595 to get −0.0428. Subtract 0.09595 ÷ 2 to get <code>d2</code> ≈ −0.0908. Add the width back to get <code>d1</code> ≈ 0.0052.</li>
<li>The normal curve has about 46.38% of its area to the left of d2 and 50.21% to the left of d1. Using unrounded values gives a weighted share value of 119.6573 and a weighted purchase cost of 111.0015. The difference is 8.6558 per share.</li>
</ol>
<p>The calculation prices a right with a conditional payment. The 46.38% is a weight under the pricing model. You would need separate evidence to make a real-world forecast about TSLA.</p>
</details>

At 40% the model gives about 8.66, too low. At 50% it gives 10.94, too high. Somewhere between them the pricing error crosses zero. The volatility that makes a chosen price match is its **implied volatility**. [SciPy’s brentq](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.brentq.html) locates the zero. Give it a function returning the price difference and two endpoints. Use a wider search range for different strikes. A quote outside the bracket deserves investigation.

```python
from scipy.optimize import brentq

def implied(strike, premium):
    def error(vol):
        return call(strike, vol) - premium

    if error(0.001) > 0 or error(3.0) < 0:
        raise ValueError("Check quote, strike, expiry and the volatility search range.")
    return brentq(error, 0.001, 3.0)

sigma = implied(anchor, row.mid)
predicted = call(target, sigma)
print(f"Implied volatility {sigma:.3%} · recovered {call(anchor, sigma):.6f}")
print(f"Frozen prediction at {target} · USD {predicted:.4f}")
```

## Open the second quote

The team assumes one volatility works at every strike. Freeze the prediction above. A match at 240 checks the calculation. What would it mean if the 245 price fell outside the entire displayed range?

```python
observed = quotes.loc[target]
gap = max(observed.bid - predicted, predicted - observed.ask, 0.0)
print(f"Observed {observed.bid:.2f} to {observed.ask:.2f} · outside by {gap:.4f}")
print(f"Volatility implied by the second midpoint {implied(target, observed.mid):.3%}")
```

The forecast is about 7.4565 against 7.35–7.40. Refitting at 245 makes that discrepancy vanish by construction. The second strike is a check within one snapshot. We have no evidence yet about performance tomorrow.

## Would choosing a different calibration price repair the miss?

**Your turn.** Replace the return line below. Fit the lower strike at its bid and again at its ask using the existing **implied** function. Send each resulting volatility into **call** at the other strike. Return those two model prices as a pair in ascending order. The second test uses 250 to catch a hardcoded result.

```python
def project_band(source, other):
    return None  # Replace with two fits and two prices.

bands = [project_band(anchor, strike) for strike in (245, 250)]
transfer_checked = False
if any(b is None for b in bands):
    print("Pass the two calibration prices into implied, then change only the strike in call.")
else:
    checks = []
    for strike, (low, high) in zip((245, 250), bands):
        recovered = [call(anchor, implied(strike, value)) for value in (low, high)]
        checks.append(max(abs(recovered[0] - row.bid), abs(recovered[1] - row.ask)) < 1e-6)
        actual = quotes.loc[strike]
        print(f"{strike} · projected {low:.4f} to {high:.4f} · observed {actual.bid:.2f} to {actual.ask:.2f}")
    transfer_checked = all(checks)
    print("Both transfers verified." if transfer_checked else "Check which strike supplies the quotes.")
```

<details><summary>Check the code and the claim</summary>
<p>Use <code>low = implied(source, quotes.loc[source, "bid"])</code>, then <code>high = implied(source, quotes.loc[source, "ask"])</code>. Finish with <code>return call(other, low), call(other, high)</code>. The checker reverses that journey to recover the starting bid and ask.</p>
<p>The range at 245 is about 7.4319–7.4811. Even its lowest price exceeds 7.40. The choice of calibration price alone cannot repair this miss under our assumptions.</p>
</details>

## Give the desk a testable proposal

Our simple model omits transaction costs, trading size and [early exercise and assignment](https://www.optionseducation.org/optionsoverview/exercising-options) on US equity options. A discrepancy warrants model review. It supplies no evidence of a profitable trade. Before extending the model, freeze the inputs and evaluate other dates and expiries. Compare against a model that lets volatility vary with strike.

```python
metrics = dict(annual_volatility=sigma, rate=rate, days=days, anchor=anchor, target=target,
               held_out_price_usd=round(predicted, 6), outside_quote_usd=round(float(gap), 6),
               transfer_checked=transfer_checked)
```

**Decision note.** Tell the pricing lead which number was fitted, which was tested and whether the bid–ask range changes your conclusion. Carry the original fitted volatility into Workshop 24.

**Move on when** you can explain why an exact fit can coexist with a failed market check and your two transferred ranges pass.

**Mental model.** Calibration finds the input that reproduces a known observation. Validation holds that input still while the evidence changes.
