How AR, MA, ARIMA, seasonal models and Kalman updates handle a surprise
# When does a bad Saturday change next week’s forecast?

Oak logged 18, 20, 22 and 24 visits on four Saturdays. Extending the pattern gave 26 for week five. Repeating the latest value gave 24. The actual count was 20. Should that one surprise lower every future forecast?

We’ll test a few explanations. The numbers below describe different possible models for the same office. I chose simple weights so we can see what they do. Five weekends would be far too little evidence to estimate all of them reliably.

## What if visits return towards a usual level?

Suppose a longer record tells us 22 is typical. The latest Saturday’s 20 sits two below that. Imagine half the gap usually survives to the next Saturday. Half of −2 is −1. Add it to 22 and you get **21**.

This is a one-lag **autoregression**, or AR(1). It uses a past observation to predict a future one.

`next estimate = 22 + 0.5 × (latest count − 22)`

If the weight were zero, the answer would be 22. With a weight of one, it would be 20. At one half, a second week without fresh news takes the prediction from 21 to 21.5. The old surprise gradually wears off.

## What if we care about the last surprise?

A second forecaster uses a typical level of 22 and predicted 22 for week five. The actual count of 20 surprised that forecaster by −2. Let half of that unexpected part carry forward. This rule also predicts 21.

Now look two weeks ahead before seeing another result. Next week’s surprise has an expected value of zero. By then the week-five surprise is too old to count. The two-week prediction is back to **22**, while our first rule predicted 21.5.

This is a **moving-average error model**, MA(1). It uses the last unexpected error. A rolling average of the last two actual counts would give (24 + 20) ÷ 2 = 22. Despite their similar names, the calculations use different inputs.

## Why did the opening say we missed by six?

Each rule keeps its own history of predictions. The growth rule expected 26. The second forecaster expected 22. Each compares the same observed 20 with its own earlier forecast. That difference is its **forecast error**. Taking the error from one model and updating another would mix two stories.

## What if the level itself keeps moving?

The changes across the five Saturdays are +2, +2, +2 and −4. Try predicting the next change as half the latest change. That gives −2. To get back to visits, add −2 to the last observed 20. The next forecast is **18**.

This toy model uses one past change, takes differences once and uses no past surprise term. Those three counts give **ARIMA(1, 1, 0)** with no constant. The letters stand for autoregressive integrated moving average. The integration step here is the addition that turned the predicted change back into a level.

More generally, in ARIMA(p, d, q), p counts past terms in the autoregression, d counts differencing passes and q counts past error terms. Bigger numbers create more ways to fit the past. Check whether they improve future predictions.

## Where did the rest of the week go?

We deliberately kept only Saturdays. Restore the daily log and last Saturday now sits seven steps back. A seasonal model can use that seven-day relationship alongside yesterday’s count. **SARIMA** adds seasonal terms. The period is seven for daily observations with a weekly cycle. For Saturdays alone, seven would reach seven weeks back.

If a promotion is already scheduled, include a calendar indicator alongside those terms. That is an example of **SARIMAX** with an external predictor. Use the plan that actually existed when you made the forecast.

## What if the counter itself is unreliable?

Suppose the underlying flow of visitors changes slowly. We expect 24. A doorway counter reports 20, but sometimes misses a group. We need to estimate the real level before projecting it forward.

Imagine the predicted level has uncertainty measured by a variance of 4, while independent measurement noise has variance 12. A more uncertain starting prediction should give the observation more influence. More measurement noise should give it less. Here the observation gets the prediction’s share of the combined variance, 4 ÷ (4 + 12) = 0.25. Move one quarter of the way from 24 to 20. Our revised estimate is **23**.

That is a scalar **Kalman filter** measurement update. The weight is called the gain. A full filter also updates its uncertainty and accounts for how much the underlying level could move before the next reading. Unlike a fixed smoothing weight, the gain can change as the quality of the evidence changes.

## What would you investigate before adding more terms?

Save each forecast before revealing the outcome. If the errors alternate predictably, or repeat every seven days, there is still structure to explain. If they all jump after the booking website changes, investigate what changed in the process. A more complicated model can easily learn a broken count.

Freeze the record at the end of week five and predict week six with each rule. The methods differ in how much of that one surprise they carry forward. Looking at week six first would let you pick a reaction after knowing its result.

## Swap the two uncertainties

Keep the prediction at 24 and the reading at 20. Now the predicted level has variance 12 and measurement noise has variance 4. Where should your estimate land? What if the counter sent nothing at all?

## Check your reasoning

The gain becomes 12 ÷ 16 = 0.75. Move three quarters of the four-visit gap, giving 21. The counter is now more trustworthy relative to the starting estimate. Without a reading, skip this measurement update. Keep the predicted 24 and its uncertainty. Recording a zero would describe an entirely different Saturday.
