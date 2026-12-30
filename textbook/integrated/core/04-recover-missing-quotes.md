# Would you deploy a model with R² above 0.999?

Five TSLA call quotes have disappeared from one historical snapshot. Engineering can either fit one model to the visible quotes or estimate each missing quote from nearby strikes. **Which proposal can you defend in front of the pricing team?** Build both and try to make your preferred one fail.

## Agree on a pass before looking at results

A buyer offers USD 4.15 and a seller wants 4.20. Their midpoint is 4.175. An estimate of 4.25 misses by just 7.5 cents, yet it lies above the entire quoted range. The desk proposes a strict screen for a follow-up trial. All five estimated midpoints must fall inside their original bid and ask, with no negative predictions. This is a fictional test for an internal review tool. No order is sent.

Keep the same five hidden strikes as Workshop 03. The remaining sixteen are our **training set**, the examples we may fit. We can see the requested strikes and stock price during the outage. Only the evaluator gets the hidden premiums. This is a cross-section from one timestamp. A future-day forecast would need a different split.

```python
import numpy as np
import pandas as pd
from pilot import case

chain = pd.DataFrame(case("tsla-calls.csv")).astype(
    {"strike": float, "bid": float, "ask": float, "spot": float})
assert not chain.duplicated(["quote_date", "expiry", "strike"]).any()
assert chain.bid.gt(0).all() and chain.bid.le(chain.ask).all()
chain = chain.sort_values("strike")
mask = chain.strike.isin([205, 225, 240, 255, 275])
train = chain.loc[~mask].copy()
requests = chain.loc[mask, ["strike", "spot"]].copy()
X = train[["strike"]].sub(train.spot, axis="index")
X.columns = ["gap"]
incoming = pd.DataFrame({"gap": requests.strike - requests.spot})
y = (train.bid + train.ask) / 2
print("Rows and columns", X.shape, incoming.shape, "· available prices", len(y))
```

`X` has one row per training contract and one column, the strike minus spot. `y` contains the corresponding midpoints in that same order. The double brackets keep a two-dimensional input table. The model gets several examples of one feature, even if only one column survives the leakage check.

## One curve or local neighbours?

If the 230 call is quoted at 15.25 and the 250 call at 5.575, a straight line joining those two reference points falls 9.675 over 20 dollars. Its **slope** is −9.675 ÷ 20 ≈ −0.484 per dollar. A line can be described by that slope and its value at gap zero, the **intercept**. Using every visible point to find the line with the smallest total squared error is **linear regression**.

Compare this global line to **interpolation**, estimating between known neighbours. For a missing 240 strike, interpolation uses the two closest visible strikes bracketing it. The line fit uses distant strikes too. Sketch how the premium changes near the high end before running either. Could one method return a negative price?

```python
from sklearn.linear_model import LinearRegression

line = LinearRegression()
line.fit(X, y)
predictions = {
    "training mean": np.full(len(requests), y.mean()),
    "one line": line.predict(incoming),
    "neighbours": np.interp(requests.strike, train.strike, y),
}
print("Slope", round(line.coef_[0], 3), "intercept", round(line.intercept_, 3))
print(requests.assign(**predictions).round(3).to_string(index=False))
```

`fit` learns the relationship from the visible rows. `predict` applies those fitted values to the unseen inputs. `np.interp` expects strikes in increasing order, which is why we sorted the rows. The training mean ignores strike completely. Any costly method should earn its place against both simple alternatives.

## Give the model just enough flexibility

A global straight line assumes the same dollar change at every strike. A curve can flatten. Offer the model both the gap and the gap squared, so its slope can change. That’s **polynomial regression**. Adding more powers might let the model chase every tiny movement and behave wildly between contracts. That is one route to **overfitting**. A rigid straight line can **underfit** by missing a repeatable bend.

**Build your own challenger.** Connect three existing components using `make_pipeline`. It calls each step in sequence, fitting any learned transformation only on the training data.

1. `StandardScaler()` subtracts the training mean and divides by the training standard deviation. This puts the inputs on a common scale before you penalise the fitted weights.
2. `PolynomialFeatures(degree=2, include_bias=False)` supplies the gap and its square. Leave the intercept to the final model.
3. `Ridge(alpha=0.01)` fits the curve with a small penalty on large coefficients. The penalty is a tunable assumption. Increasing it can stabilise a noisy fit or erase useful variation.

<details><summary>Trace one row through all three steps</summary>
<p>Suppose the training gaps have mean 2 and standard deviation 4 dollars. A gap of 10 is 8 dollars above the mean. Dividing by 4 gives 2, or two standard deviations above average. The next step supplies 2 and its square, 4. If the fitted intercept is 8 and the two weights are −3 and 0.5, the price is 8 − 3 × 2 + 0.5 × 4 = 4 dollars. These are illustrative numbers.</p>
<p>Scoring a new batch with a freshly calculated mean would move the very same contract to a different position on the curve. Keep the training transformation attached to the model. That is one reason to use a pipeline.</p>
</details>

Return the fitted pipeline. The check will change every training premium by one dollar to catch a model that ignores its inputs or uses stale values. The worked alternatives still run if you leave the exercise blank.

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import Ridge

def train_curve(inputs, target):
    return None  # Create the pipeline and fit it.

curve = train_curve(X, y)
curve_ok = False
if curve is not None:
    first = curve.predict(incoming)
    updated = train_curve(X, y + 1)
    curve_ok = bool(np.allclose(updated.predict(incoming), first + 1)
                    and np.isfinite(first).all() and not np.allclose(first, predictions["one line"]))
    predictions["curve"] = first
else:
    predictions.pop("curve", None)
print("Challenger passed the training check", curve_ok)
```

<details><summary>Compare the implementation after attempting it</summary>
<pre>def train_curve(inputs, target):
    model = make_pipeline(StandardScaler(),
                          PolynomialFeatures(degree=2, include_bias=False),
                          Ridge(alpha=0.01))
    return model.fit(inputs, target)</pre>
<p>Check that you pass the function arguments to fit. Reusing the global <code>y</code> can make the first run look correct and the second fail. The intercept can absorb a common price shift. A passing check still says nothing about how accurate the estimates are.</p>
</details>

## What does the error cost?

Three illustrative prices are 2, 4 and 6. You predicted 2, 4 and 5. Actual minus predicted gives **residuals** of 0, 0 and 1. A positive residual means we estimated too little.

| Question | How to compute it | Here |
|---|---|---:|
| How large is a typical miss? | Average the absolute misses, the **mean absolute error (MAE)** | 1 ÷ 3 ≈ 0.33 |
| What if large misses matter more? | Average the squared misses, the **mean squared error (MSE)** | 1 ÷ 3 in squared dollars |
| How do I express that in dollars? | Take the square root, the **root mean squared error (RMSE)** | √(1 ÷ 3) ≈ 0.58 |
| How much of the benchmark error did we remove? | Compare with always guessing the test mean of 4 | 1 − 1 ÷ 8 = 0.875 |

For the last row the benchmark misses by −2, 0 and 2, so its squared misses sum to 4 + 0 + 4 = 8. Our model leaves 1. We removed seven eighths of that squared error. This measure is **R²**, read “R-squared”, also called the coefficient of determination.

**R² = 1 − SSE ÷ SST.** Read [R²](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html) as “R squared”. Start with one and subtract the fraction of the benchmark error that remains. SSE is the sum of squared prediction errors. SST is the sum of squared distances of the actual prices from their own mean. The test mean is known only after the outage. That’s why we also keep a baseline using the training mean.

<details><summary>Can R² go negative? Is it the square of correlation?</summary>
<p>Predict 5, 7 and 9 for the same three prices. Pearson correlation is exactly 1. The three errors of 3 give SSE of 27, so R² is 1 − 27 ÷ 8 = −2.375. We lost to the benchmark. Squaring Pearson correlation would hide the constant bias. Equality with squared correlation holds in specific settings such as a one-input least-squares line fitted with an intercept and evaluated on the same nonconstant training data.</p>
<p>R² of 1 indicates a perfect fit when the targets vary. Zero matches the mean benchmark. When all actual prices are identical the denominator is zero. Use absolute errors. In scikit-learn <code>force_finite=False</code> exposes that undefined case. Adjusted R² penalises extra inputs in a training fit. It cannot replace a new test period.</p>
</details>

<details><summary>Why skip a percentage score on cheap contracts?</summary>
<p>Missing by 0.10 on a 0.50 premium is a 20% error. The same miss on 50 is only 0.2%. Averaging these percentages gives each cheap contract disproportionate influence for a fixed dollar miss. A zero price makes the usual percentage undefined. Choose the unit that matches the cost of an error.</p>
</details>

## Reveal the five quotes and make the call

Look at both the summary and the biggest individual miss. If the spread test fails, identify the exact contract to show an engineer. Do this before changing any settings.

```python
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

answers = chain.loc[mask, ["strike", "bid", "ask"]]
actual = (answers.bid + answers.ask) / 2

def score(predicted):
    inside = answers.bid.le(predicted) & answers.ask.ge(predicted)
    worst = (actual - predicted).abs().idxmax()
    return dict(MAE=mean_absolute_error(actual, predicted),
                RMSE=root_mean_squared_error(actual, predicted),
                R2=r2_score(actual, predicted, force_finite=False),
                inside=int(inside.sum()), worst_strike=int(answers.loc[worst, "strike"]),
                negatives=int((predicted < 0).sum()))

report = pd.DataFrame({name: score(p) for name, p in predictions.items()}).T
print(report.round(5).to_string())
print(answers.assign(**predictions).round(4).to_string(index=False))
```

<details><summary>The headline score looks extraordinary. Where is the failure?</summary>
<p>Interpolation reaches R² of about 0.99985. Every estimate still falls outside the original bid–ask range. At strike 240 the adjacent midpoints are 12.20 and 7.375. Their average is 9.7875, above the ask of 9.60. The global line even assigns a negative value to the 275 call. The wide price range across contracts makes errors of a few cents look small in R².</p>
<p>With the suggested curve the MAE is about USD 0.399 against USD 0.139 for interpolation. Extra complexity bought no improvement on this test. The exercise uses a tiny sample. Repeating it on adjacent strikes from the same day cannot establish how a new day would behave.</p>
</details>

## Repair a dangerous fallback

A new request arrives for strike 305, outside the file. `np.interp` silently repeats the last known value. Returning that number could make a stale feed look healthy. Build a second estimator using SciPy’s shape-preserving cubic interpolation. It fits local smooth segments while preserving monotonicity on this chain. Disable **extrapolation**, estimating beyond observed data.

**Your turn.** Create `PchipInterpolator(train.strike, y, extrapolate=False)` and call it on both the requests and the outside strike. Use `np.isnan` to recognise a referral. Compare the repaired method with the earlier table. These five labels have now influenced your method choice, so this is a development check.

```python
from scipy.interpolate import PchipInterpolator

repair = None  # Build your interpolator.
outside = 305
print("Old fallback", np.interp(outside, train.strike, y))
safe = False
if repair is not None:
    safe = bool(np.isnan(repair(outside)) and np.isfinite(repair(requests.strike)).all())
    print("Refers unknown range", safe, "· revised scores", score(repair(requests.strike)))
metrics = dict(held_out_contracts=len(answers), neighbour_r2=round(float(report.loc["neighbours", "R2"]), 6),
               neighbour_mae_usd=round(float(report.loc["neighbours", "MAE"]), 4),
               neighbour_inside=int(report.loc["neighbours", "inside"]),
               curve_checked=curve_ok, referral_checked=safe, model_checked=curve_ok and safe)
```

<details><summary>Check the recovery decision</summary>
<p>Set <code>repair = PchipInterpolator(train.strike, y, extrapolate=False)</code>. Three of the five estimates are now inside the quotes. The 240 and 255 calls still fail. Route the outside strike to manual review. Require fresh dates, more expiries and clustered outages before any expansion.</p>
</details>

**Decision note.** Give a one-minute pitch. Show one high R², the row that invalidates the claim, the simplest working baseline and the next data you would request. Workshops 23–24 will revisit this chain with a pricing model and Qiskit.

**Move on when** you can fit a new pipeline, change the outage safely and explain why a lower average error can still miss the desk’s requirement.

**Mental model.** A score compresses a set of errors into one number. Judge a model against an available alternative and inspect the specific failure that would stop you using it.
