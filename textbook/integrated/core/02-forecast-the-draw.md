# How much borrowing capacity should Treasury reserve?

At 16:00 on Friday the desk must reserve tomorrow’s borrowing capacity. Booking more gives Treasury room to handle a delay. Reserving unused capacity costs money. A colleague proposes predicting the average draw and reserving exactly that amount. Which contractual terms would you need before judging that idea?

Use the Saturday ladder without the optional cash buffer. Each replay day has the same scheduled payouts and one uncertain receipt. The peak is AED 3.5 million when C01 settles at 11:00 and AED 6.5 million when it settles at 17:00. The bank currently has a four-million line. First compare proposed bookings assuming the lender will resize the line. Then check whether the chosen policy is deliverable.

```python
from pilot import result

saved = result(1).get("metrics", {})
low = saved.get("base_draw_aed", 3_500_000)
high = saved.get("delayed_draw_aed", 6_500_000)
line = saved.get("committed_line_aed", 4_000_000)
print("Saved ladder" if saved else "Worked example", low, high, line)
assert high > low
```

## Turn an error into a funding cost

Suppose emergency borrowing is always available for now. Each dirham of excess capacity costs one basis point per day. Each dirham of missing capacity costs four basis points in extra emergency charges. One basis point is one ten-thousandth. These invented penalties capture the incremental cost of a booking error. Interest on the amount actually drawn is common to both strategies and excluded.

The two possible peaks differ by three million. If the desk books low and the receipt arrives late, it incurs AED 1,200. If it books high and the receipt arrives on time, it incurs AED 300. At a delay probability of 25%, which mistake would you risk? Compare the expected penalty for each endpoint with booking the mean.

Read each fork as a possible future after you have committed to a booking. Only one branch will occur. The fees are in AED.

<pre>Reserve 3.5 million
├─ on time (75%) → matches the need              →     0
└─ late    (25%) → 3,000,000 × 4 ÷ 10,000       → 1,200

Reserve 6.5 million
├─ on time (75%) → 3,000,000 × 1 ÷ 10,000       →   300
└─ late    (25%) → matches the need              →     0</pre>

Imagine four days with exactly one delay. Booking low costs 1,200 once, or 300 per day. Booking high costs 300 three times, or 225 per day. The average need is 3.5 + 0.25 × 3 = 4.25 million. That middle booking leaves 0.75 million idle on three days and is 2.25 million short on the fourth. Its daily average fee is (3 × 75 + 900) ÷ 4 = 281.25.

The code calls the delay chance `p`. The other chance is `1 − p` because the receipt is either late or on time. Weight each cost by the chance of following its branch and add. This probability-weighted average is the **expected cost**.

```python
def penalty(booked, needed, short_bp):
    gap = needed - booked
    return (short_bp * max(gap, 0) + max(-gap, 0)) / 10_000

p = 0.25
for booked in (low, low + p * (high - low), high):
    average = (1 - p) * penalty(booked, low, 4) + p * penalty(booked, high, 4)
    print("Booked", booked, "Expected penalty in AED", average)
```

Booking high costs AED 225 on average, compared with AED 300 for low and AED 281.25 for the mean. For each additional dirham booked between the peaks, the expected saving in basis points is four times the delay probability minus the probability of timely settlement. That saving crosses zero at 20%. The slope is constant between peaks, so an endpoint minimises expected cost. At a tie we choose high for its margin of safety.

To find the switch point, set the two expected fees equal. Low costs `1200 × p` and high costs `300 × (1 − p)`. Divide both sides by 300 to get `4p = 1 − p`, where `4p` means four times the chance of delay. Add `p` to both sides and you have `5p = 1`. Divide by five. One late day in five is enough to remove the cost advantage of booking low.

Under these prices and unlimited backup, the cost-minimising rule can target coverage of four days out of five. The smallest amount covering that share of a distribution is its **80th percentile**. Workshop 18 builds this rule from a different pair of costs. First we need to decide what makes a good numerical forecast.

## How far off was the forecast?

Return to our four days. Work in **millions of AED**. Three draws were 3.5 and one was 6.5. Sorting gives 3.5, 3.5, 3.5, 6.5. The two middle values are both 3.5, so the **median** is 3.5. The **mean** shares the total evenly across the days. It is 17 ÷ 4 = 4.25. One late receipt pulls the mean up while leaving the middle unchanged.

Suppose the desk predicted 3.5 on the first three days and 5 on the fourth. Compare each prediction with the peak borrowing actually needed that day. Subtract forecast from actual to get a **residual**. Positive means we predicted too little.

| Day | Actual | Forecast | Residual | Residual squared | Squared miss if we always guessed 4.25 |
|---|---:|---:|---:|---:|---:|
| 1 | 3.5 | 3.5 | 0 | 0 | 0.5625 |
| 2 | 3.5 | 3.5 | 0 | 0 | 0.5625 |
| 3 | 3.5 | 3.5 | 0 | 0 | 0.5625 |
| 4 | 6.5 | 5.0 | 1.5 | 2.25 | 5.0625 |
| Total | 17 | 15.5 | 1.5 | 2.25 | 6.75 |

Read the fourth row. Our forecast missed by 6.5 − 5 = 1.5. Squaring gives 1.5 × 1.5 = 2.25. The constant guess missed by 6.5 − 4.25 = 2.25, whose square is 5.0625.

- **Mean absolute error (MAE)** asks how far off we were on an average day. Ignore the signs and average the distances. Here 1.5 ÷ 4 = 0.375 million, or AED 375,000.
- **Mean squared error (MSE)** averages the squared misses. Here 2.25 ÷ 4 = 0.5625 in squared millions. Doubling a miss multiplies its contribution by four.
- **Root mean squared error (RMSE)** takes the square root after averaging. Here √0.5625 = 0.75 million. This restores the currency units while retaining the heavier penalty on big misses.

<details><summary>How are variance and standard deviation related to those errors?</summary>
<p>Look at the last column. Predicting the same mean every day measures how much the draws themselves vary. Divide the sum of 6.75 by four to get the <b>variance</b> of these four values, 1.6875. Take the square root to get their <b>standard deviation</b>, about 1.30 million. RMSE measures distance from a model’s forecasts. Standard deviation measures spread around the mean.</p>
<p>Here we describe the whole four-day list. When estimating a wider population’s variance from an independent random sample, the usual sample variance divides by one fewer than the number of observations. Estimating the mean from the same sample leaves the deviations constrained to sum to zero.</p>
</details>

## What does R² of 0.67 actually mean?

The constant mean left 6.75 squared units of error. Our forecast left 2.25. Divide 2.25 by 6.75 to see that one third of the original error remains. Subtract that fraction from one. We removed two thirds, or about 67%, of the mean benchmark’s squared error on these days.

That relative improvement is **R²**, read “R-squared”, also called the **coefficient of determination**. You may see it typed as `R^2`. A score of 0.67 can coexist with a single AED 1.5 million shortfall. It says nothing about the percentage of payments that settled on time.

`R² = 1 − SSE / SST`

Read this as “one minus the share of variation left in the errors”. **SSE** adds the squared residuals in the next-to-last column. **SST** adds the squared distances from the actuals’ mean in the final column. We can use the realised mean to score a completed period. To choose a forecast for tomorrow, we also need a baseline we could have issued at the time.

```python
from math import sqrt
from statistics import mean

def forecast_scores(actual, predicted):
    if len(actual) < 2 or len(actual) != len(predicted):
        raise ValueError("Pair at least two actuals with forecasts for the same dates.")
    errors = [y - guess for y, guess in zip(actual, predicted)]
    centre = mean(actual)
    sse = sum(e**2 for e in errors)
    sst = sum((y - centre)**2 for y in actual)
    mse = sse / len(actual)
    return dict(mae=mean(map(abs, errors)), mse=mse, rmse=sqrt(mse),
                r2=1 - sse / sst if sst else None)

actual_four = [3.5, 3.5, 3.5, 6.5]
last_guess = 5.0  # Try 6.5, then 3.5.
for label, guesses in [("Desk", [3.5, 3.5, 3.5, last_guess]),
                       ("Mean", [4.25] * 4), ("Always high", [6.5] * 4)]:
    stats = forecast_scores(actual_four, guesses)
    print(label, {key: None if value is None else round(value, 4) for key, value in stats.items()})
```

**Change one input.** Set `last_guess` to 3.5. Predict the sign of R² before rerunning the cell. Can it go below zero?

<details><summary>Check 1, 0, negative and undefined R²</summary>
<p>A perfect forecast has zero squared error and R² = 1. Matching the mean’s total squared error gives 0. Always guessing 3.5 leaves 9, so R² = 1 − 9 ÷ 6.75 ≈ −0.33. Negative means the predictions lost to the mean on this sample. If every actual draw were identical, the mean would already have zero error. Division by zero makes this comparison undefined, so the function returns <code>None</code> for R². MAE and RMSE still work.</p>
<p>Always booking 6.5 gives R² = −3 yet covers every day. It also costs AED 225 per day here, less than the mean booking’s AED 281.25. Paying for protection can make sense even when that amount is a poor prediction. Keep the forecast and the reserve decision separate.</p>
</details>

<details><summary>Should a supplier report adjusted R² or percentage error instead?</summary>
<p>Adding a column to an ordinary least-squares fit cannot lower training R² on the same rows. The old fit is still available by setting the new weight to zero. <b>Adjusted R²</b> penalises extra inputs relative to sample size and can fall. Neither score replaces evaluation on later days.</p>
<p>For <b>mean absolute percentage error</b> (MAPE), divide each absolute miss by the actual draw that day, then average and express as a percentage. On day four the original percentage error was 1.5 ÷ 6.5 ≈ 23.1%. The three earlier misses were zero, so the four-day average is about 5.8%. If a day needs zero borrowing, the percentage is undefined. A small actual draw can also dominate the score. Keep the AED miss beside it.</p>
</details>

## Replay each booking as it happened

The payer sometimes sends a warning before the cutoff. A one in the first list means the warning was available at booking. A one in the second means the receipt ultimately arrived late. Assume each outcome is verified by the next booking. These twenty invented days are ordered from earliest to latest.

```python
warning = [0,0,1,0,1,0,0,1,0,0,1,0, 0,1,0,1,0,1,0,0]
delayed = [0,0,1,0,0,0,0,1,0,0,1,0, 1,0,0,1,0,1,0,0]

def estimate(day, lag=1):
    past = [delayed[i] for i in range(max(0, day - lag + 1))
            if warning[i] == warning[day]]
    return sum(past) / len(past) if past else 1.0

print("Day 13 estimate", estimate(12))
```

## Learn a straight line from the warning

Use only the first twelve days. The eight quiet days all needed 3.5 million. Of four warning days, one needed 3.5 and three needed 6.5. Their mean is (3.5 + 3 × 6.5) ÷ 4 = 5.75 million. A warning raises the fitted forecast by 5.75 − 3.5 = 2.25 million.

We can express those two group averages in one line. **Predicted draw = 3.5 + 2.25 × warning**, in millions. Put in 0 for quiet and 1 for a warning. The starting value 3.5 is the **intercept**. The change of 2.25 for one step in the input is the **slope**. This is **linear regression** with one binary input. It describes an association. Sending a warning would not itself create a delay.

Why choose those averages? Within a group, the mean gives the smallest sum of squared misses. Moving the forecast away from it adds error overall because the deviations around the mean already balance. Fitting a line by minimising that sum is called **ordinary least squares**. With only two distinct input values, a line can pass through both group means.

```python
# Fit once on days 1–12. Each output is a peak draw in millions of AED.
draws = [(high if late else low) / 1_000_000 for late in delayed]
train_end = 12
def group_mean(flag):
    return mean(draws[i] for i in range(train_end) if warning[i] == flag)

intercept = group_mean(0)
slope = group_mean(1) - intercept
predictions = [intercept + slope * flag for flag in warning]
fit_stats = forecast_scores(draws[:train_end], predictions[:train_end])
later_stats = forecast_scores(draws[train_end:], predictions[train_end:])
baseline = [mean(draws[:train_end])] * (len(draws) - train_end)
baseline_stats = forecast_scores(draws[train_end:], baseline)
for name, report_card in [("Training", fit_stats), ("Later", later_stats),
                           ("Earlier mean on later days", baseline_stats)]:
    score = report_card["r2"]
    print(name, "R²", round(score, 3) if score is not None else "undefined",
          "MAE in millions", report_card["mae"])
```

<details><summary>R² fell from 0.67 to 0.10. Did we prove overfitting?</summary>
<p>On day 13 a quiet day needed 6.5 instead of 3.5. That one miss contributes 9 to the later squared error of 15.1875. The eight later draws have a mean of 4.625 and a total squared spread of 16.875. The score is 1 − 15.1875 ÷ 16.875 = 0.10. The earlier mean of 4.25 was available at booking and scores about −0.067 on those same days.</p>
<p>The fitted rule beat that available baseline, but eight days give little evidence about repeatability. Compare more untouched periods and check when warnings arrived before blaming model complexity. Workshop 06 tests overfitting directly.</p>
</details>

## Turn the forecast into a booking

The frozen line above predicts an average amount. Now let the desk update the chance of delay after each completed day and apply the fee threshold. With a 75% chance, the predicted mean is 3.5 + 0.75 × 3 = 5.75 million. The desk books 6.5 because 75% exceeds the 20% switch point.

The first twelve days form the initial training sample. Each subsequent day becomes a new forecast origin. Refit using all available earlier outcomes with the same warning state. With no comparable history, reserve high as a precaution. Test fixed low and high bookings alongside this rule on the same dates.

```python
def replay(short_bp, lag=1):
    threshold = 1 / (1 + short_bp)
    rows = {name: [] for name in ("low", "high", "forecast")}
    for day in range(12, len(delayed)):
        probability = estimate(day, lag)
        reserve = high if probability >= threshold else low
        needed = high if delayed[day] else low
        for name, booked in (("low", low), ("high", high), ("forecast", reserve)):
            rows[name].append((booked, needed))
        print(day + 1, f"{probability:.0%}", reserve, needed)
    return rows

def report(rows, short_bp):
    totals = {}
    for name, pairs in rows.items():
        cost = sum(penalty(b, n, short_bp) for b, n in pairs)
        misses = sum(n > b for b, n in pairs)
        worst = max(max(n - b, 0) for b, n in pairs)
        totals[name] = (cost, misses, worst)
        print(name, "AED", cost, "days short", misses, "largest gap", worst)
    return totals

bookings = replay(4)
scores = report(bookings, 4)
```

The forecast and the high booking each cost AED 1,500. Day 13 explains why that tie matters. None of eight earlier days without warnings had a delay. The next one does. The forecast needs three million in emergency cash. Booking high never needs emergency funding in this sample. Eight test days offer little evidence about a future service guarantee.

**Why replay in order?** On day 13 you could only use the first twelve days. Once day 13 closes, you may use it for day 14. Moving this boundary forward is called **walk-forward validation**. A warning created after Friday’s cutoff may predict Saturday perfectly in a spreadsheet while being useless to the person booking the line. Save the warning as it actually arrived, including its timestamp.

## Remove the backup lender

A lower emergency charge sounds attractive. Predict the new threshold at two basis points. Then suppose the lender can only cover AED 1.5 million of each shortfall. Test which strategies can honour both possible receipt times, including a delay on a day without a warning. Then change the backup to AED 3 million. Does that make the forecast deliverable within today’s committed limit?

```python
rate, backup = 2, 1_500_000
trial = replay(rate)
trial_scores = report(trial, rate)
for name, pairs in trial.items():
    required_line = max(b for b, n in pairs)
    robust = all(b + backup >= high for b, n in pairs)
    print(name, "covers either outcome", robust, "extra line", max(0, required_line - line))
```

<details><summary>Check the revised contract</summary>

The threshold rises to one third. The forecast costs AED 900 under unlimited emergency access. With the cap, a low booking can only reach AED 5 million. Of these three rules only booking high covers either outcome at every tested origin. It still requires an additional AED 2.5 million of committed capacity. A fourth option could reserve AED 5 million if the entire backup were contractually reliable. With three million of backup even the low booking covers the delay. The forecast still requests AED 6.5 million on warning days, above the existing four-million limit.

</details>

```python
metrics = dict(training_r2=fit_stats["r2"], later_r2=later_stats["r2"],
               later_mae_aed=round(later_stats["mae"] * 1_000_000, 2),
               forecast_penalty_aed=scores["forecast"][0],
               high_penalty_aed=scores["high"][0], forecast_short_days=scores["forecast"][1],
               worst_shortfall_aed=scores["forecast"][2], extra_line_aed=max(0, high - line))
```

<details><summary>Could the bank pledge a security to fill the gap?</summary>
<p>Suppose a lender accepts an unpledged AED 1 million security and lends 90% of its price. The 10% discount is a haircut. That releases 1,000,000 × 0.90 = AED 900,000, leaving 1.6 million of a 2.5 million gap. If the security already backs the first line or the lender cannot settle before 13:00, count zero additional cash at that hour.</p>
<p>A liquidity coverage ratio compares a stock of high-quality liquid assets to net cash outflows in a 30-day stress. Test the actual transfer time separately. A healthy month-long assessment alone cannot tell you which account is funded at 13:00.</p>
</details>

<details><summary>If the emergency fee fell to one basis point, would you still switch at 20%?</summary>
<p>The two mistakes now cost the same per dirham. Booking low costs 300 times the delay chance. Booking high costs 300 times the on-time chance. They tie when each is 50%, assuming the lender will always cover the gap.</p>
</details>

**Move on when** you can interpret R² against its benchmark, replay a day without future labels and explain why the cheapest safe booking may differ from the best forecast. Defer seasonal models until you have longer histories.

**Decision note.** Choose a booking rule for the capped contract. State the capacity Treasury must secure and one timestamp you would verify before trusting the warning.

**Mental model.** R² compares squared errors with the mean, while MAE and RMSE put misses back into money. The price of each mistake and the cash actually available determine which amount to reserve.
