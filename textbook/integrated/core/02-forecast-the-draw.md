# How much borrowing capacity should Treasury reserve?

At 16:00 on Friday the desk must reserve tomorrow’s borrowing capacity. Booking more gives Treasury room to handle a delay. Reserving unused capacity costs money. A colleague proposes predicting the average draw and reserving exactly that amount. Which contractual terms would you need before judging that idea?

Use the Saturday ladder without the optional cash buffer. Each day we study has the same scheduled payouts and one uncertain receipt. The peak is AED 3.5 million when C01 settles at 11:00 and AED 6.5 million when it settles at 17:00. The bank currently has a four-million line. First compare proposed bookings assuming the lender will resize the line. Then check whether the chosen policy is deliverable.

The key question is what happens when a payment is due and the booked amount falls short. Ask what emergency cash costs, how much the lender guarantees and how quickly it can arrive.

## Turn an error into a funding cost

Suppose emergency borrowing is always available for now. Each dirham of excess capacity costs one basis point per day. Each dirham of missing capacity costs four basis points in extra emergency charges. One basis point is one ten-thousandth. These invented penalties capture the incremental cost of a booking error. Interest on the amount actually drawn is common to both strategies and excluded.

The two possible peaks differ by three million. We’ll call booking 3.5 million “low” and 6.5 million “high”. If the desk books low and the receipt arrives late, it incurs AED 1,200. If it books high and the receipt arrives on time, it incurs AED 300. At a delay probability of 25%, which mistake would you risk? Compare the expected penalty for each endpoint with booking the mean.

Read each fork as a possible future after you have committed to a booking. Only one branch will occur. The fees are in AED.

<pre>Reserve 3.5 million
├─ on time (75%) → matches the need              →     0
└─ late    (25%) → 3,000,000 × 4 ÷ 10,000       → 1,200

Reserve 6.5 million
├─ on time (75%) → 3,000,000 × 1 ÷ 10,000       →   300
└─ late    (25%) → matches the need              →     0</pre>

Imagine four days with exactly one delay. Booking low costs 1,200 once, or 300 per day. Booking high costs 300 three times, or 225 per day. The average need is 3.5 + 0.25 × 3 = 4.25 million. That middle booking leaves 0.75 million idle on three days and is 2.25 million short on the fourth. Its daily average fee is (3 × 75 + 900) ÷ 4 = 281.25.

| Amount booked in millions | Fee on time | Fee if late | Average daily fee at 25% delays |
|---|---:|---:|---:|
| 3.5 | AED 0 | AED 1,200 | AED 300 |
| 4.25 | AED 75 | AED 900 | AED 281.25 |
| 6.5 | AED 300 | AED 0 | **AED 225** |

Weight each fee by the chance of that outcome, then add. This is the **expected cost**. Here the larger booking saves 281.25 − 225 = AED 56.25 a day compared with booking the average draw.

<details><summary>How often must delays happen for it to be worth reserving the full amount?</summary>
<p>One delay in five costs AED 1,200 if we always reserve 3.5 million. The four on-time days cost 4 × 300 = AED 1,200 if we always reserve 6.5 million. The two bookings tie at 20%.</p>
<p>Call the chance of delay <b>p</b>. The on-time chance is 1 − p. At the tie, 1,200 × p = 300 × (1 − p). Divide both sides by 300 to get 4p = 1 − p. Add p to both sides to get 5p = 1. Divide by five to get p = 0.2.</p>
<p>Each additional dirham between the two peaks saves four basis points when late and costs one when on time. The trade-off stays the same throughout that interval. Above 20% book high, below 20% book low. At the tie our desk chooses the larger cushion.</p>
</details>

One delay costs the same as four days of unused capacity. That is why the desk books high when it expects a delay at least one day in five. This **20% delay threshold** has another interpretation. With unlimited backup under these prices, the desk aims to cover at least 80% of days with the initial booking. The smallest amount covering that share of a distribution is its **80th percentile**. Workshop 18 builds this rule from a different pair of costs. First we need to decide what makes a good numerical forecast.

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

Predicting the same mean each day left 6.75 squared units of error. Our forecast left 2.25. Divide 2.25 by 6.75 to see that one third of the original error remains. Subtract that fraction from one. We removed two thirds, or about 67%, of the mean benchmark’s squared error on these days.

That relative improvement is **R²**, read “R-squared”, also called the **coefficient of determination**. A score of 0.67 can coexist with a single AED 1.5 million shortfall. It says nothing about the percentage of payments that settled on time.

**R² = 1 − SSE ÷ SST**

Read this as “one minus the share of variation left in the errors”. **SSE** adds the squared residuals in the next-to-last column. **SST** adds the squared distances from the actuals’ mean in the final column. We can use the realised mean to score a completed period. To choose a forecast for tomorrow, we also need a baseline we could have issued at the time.

Suppose the desk had guessed 3.5 on the last day too. The miss would be 6.5 − 3.5 = 3. Squaring gives 9. Can R² go below zero?

<details><summary>Check 1, 0, negative and undefined R²</summary>
<p>A perfect forecast has zero squared error and R² = 1. Matching the mean’s total squared error gives 0. Always guessing 3.5 leaves 9, so R² = 1 − 9 ÷ 6.75 ≈ −0.33. Negative means the predictions lost to the mean on this sample. If every actual draw were identical, the mean would already have zero error. Division by zero makes this comparison undefined. MAE and RMSE still work.</p>
<p>Always predicting 6.5 gives three misses of 3, so R² = 1 − 27 ÷ 6.75 = −3. Reserving that amount covers every day. It also costs AED 225 per day here, less than the mean booking’s AED 281.25. Paying for protection can make sense even when that amount is a poor prediction. Keep the forecast and the reserve decision separate.</p>
</details>

<details><summary>Should a supplier report adjusted R² or percentage error instead?</summary>
<p>Adding a column to an ordinary least-squares fit cannot lower training R² on the same rows. The old fit is still available by setting the new weight to zero. <b>Adjusted R²</b> penalises extra inputs relative to sample size and can fall. Neither score replaces evaluation on later days.</p>
<p>For <b>mean absolute percentage error</b> (MAPE), divide each absolute miss by the actual draw that day, then average and express as a percentage. On day four the original percentage error was 1.5 ÷ 6.5 ≈ 23.1%. The three earlier misses were zero, so the four-day average is about 5.8%. If a day needs zero borrowing, the percentage is undefined. A small actual draw can also dominate the score. Keep the AED miss beside it.</p>
</details>

## Can a warning improve the forecast?

The payer sometimes sends a warning before Friday’s 16:00 cutoff. We have twenty fictional days. For the first twelve, group days by what the desk knew at booking. Keep the next eight aside to see whether the same pattern holds.

| Information at booking | On time | Late | Chance of delay in this history |
|---|---:|---:|---:|
| Quiet | 8 | 0 | 0 of 8 = 0% |
| Warning | 1 | 3 | 3 of 4 = 75% |

A quiet day has never gone wrong in this small sample. Would you guarantee the next one?

Use only the first twelve days. The eight quiet days all needed 3.5 million. Of four warning days, one needed 3.5 and three needed 6.5. Their mean is (3.5 + 3 × 6.5) ÷ 4 = 5.75 million. A warning raises the fitted forecast by 5.75 − 3.5 = 2.25 million.

We can express those two group averages in one line. **Predicted draw = 3.5 + 2.25 × warning**, in millions. Put in 0 for quiet and 1 for a warning. The starting value 3.5 is the **intercept**. The change of 2.25 for one step in the input is the **slope**. This is **linear regression** with one binary input. It describes an association. Sending a warning would not itself create a delay.

Why choose those averages? Within a group, the mean gives the smallest sum of squared misses. Moving the forecast away from it adds error overall because the deviations around the mean already balance. Fitting a line by minimising that sum is called **ordinary least squares**. With only two distinct input values, a line can pass through both group means.

Keep the forecasts fixed at 3.5 on quiet days and 5.75 on warning days. On the next eight days, one of five quiet days is late and two of three warning days are late. Here is where the misses come from.

| Later days | Days | Actual minus forecast, millions | Total squared error |
|---|---:|---:|---:|
| Quiet and on time | 4 | 3.5 − 3.5 = 0 | 0 |
| Quiet and late | 1 | 6.5 − 3.5 = 3 | 9 |
| Warning and on time | 1 | 3.5 − 5.75 = −2.25 | 5.0625 |
| Warning and late | 2 | 6.5 − 5.75 = 0.75 | 2 × 0.5625 = 1.125 |

Add the distances without signs. The average miss is (3 + 2.25 + 2 × 0.75) ÷ 8 = 0.84375 million, or **AED 843,750**. Add the last column instead and the total squared error is 15.1875.

| When scored | Squared error of forecast | Squared error of that period’s mean | R² |
|---|---:|---:|---:|
| First 12 days, used to fit the line | 6.75 | 20.25 | 1 − 6.75 ÷ 20.25 ≈ 0.67 |
| Next 8 days, held aside | 15.1875 | 16.875 | 1 − 15.1875 ÷ 16.875 = 0.10 |

<details><summary>R² fell from 0.67 to 0.10. Did we prove overfitting?</summary>
<p>On day 13 a quiet day needed 6.5 instead of 3.5. That one miss contributes 9 to the later squared error of 15.1875. The eight later draws have a mean of 4.625 and a total squared spread of 16.875. The score is 1 − 15.1875 ÷ 16.875 = 0.10. The earlier mean of 4.25 was available at booking and scores about −0.067 on those same days.</p>
<p>The fitted rule beat that available baseline, but eight days give little evidence about repeatability. Compare more untouched periods and check when warnings arrived before blaming model complexity. Workshop 06 tests overfitting directly.</p>
</details>

## Turn the forecast into a booking

Our regression predicts an average draw. Now let the desk update the chance of delay after each completed day and apply the fee threshold. With a 75% chance, the predicted mean is 3.5 + 0.75 × 3 = 5.75 million. The desk books 6.5 because 75% exceeds the 20% switch point.

At each booking, look back at completed days with the same warning status. For day 13, none of eight quiet days had a delay, so the desk books 3.5 million. The receipt is late. By the next quiet day, day 15, we have seen one delay in nine quiet days. Assume each outcome is confirmed before the next booking.

| Day | Signal | Earlier delays in that group | Booked, millions | Needed, millions | Fee in AED |
|---|---|---:|---:|---:|---:|
| 13 | Quiet | 0 of 8 | 3.5 | 6.5 | 1,200 |
| 14 | Warning | 3 of 4 | 6.5 | 3.5 | 300 |
| 15 | Quiet | 1 of 9 | 3.5 | 3.5 | 0 |
| 16 | Warning | 3 of 5 | 6.5 | 6.5 | 0 |
| 17 | Quiet | 1 of 10 | 3.5 | 3.5 | 0 |
| 18 | Warning | 4 of 6 | 6.5 | 6.5 | 0 |
| 19 | Quiet | 1 of 11 | 3.5 | 3.5 | 0 |
| 20 | Quiet | 1 of 12 | 3.5 | 3.5 | 0 |

Always booking low would cost 3 × 1,200 = AED 3,600. Always booking high would cost 5 × 300 = AED 1,500. The warning rule costs 1,200 + 300 = AED 1,500.

Day 13 explains why the tie matters. Following the warning rule requires three million in emergency cash that day. Booking high never needs emergency funding in this sample. Eight test days offer little evidence about a future service guarantee.

**Why replay in order?** On day 13 you could only use the first twelve days. Once day 13 closes, you may use it for day 14. Moving this boundary forward is called **walk-forward validation**. A warning created after Friday’s cutoff may predict Saturday perfectly in a spreadsheet while being useless to the person booking the line. Save the warning as it actually arrived, including its timestamp.

## What if the lender caps emergency cash?

The lender cuts the emergency charge to two basis points. On a three-million gap the fee falls to AED 600. The price of leaving three million unused is still AED 300. Could Treasury now justify booking less?

<details><summary>First compare fees with unlimited backup</summary>
<p>One delay now costs as much as two days of unused capacity. That makes the switch point one delay in three. None of the eight bookings crosses to the other side of the new threshold. Across all eight days the warning rule incurs charges only on days 13 and 14. It costs 600 + 300 = AED 900 altogether, compared with 1,800 for always low and 1,500 for always high.</p>
</details>

Now the lender limits emergency cash to AED 1.5 million. A low booking can reach only 3.5 + 1.5 = 5 million. Day 13 needs 6.5 million. The lower fee estimate assumed the lender could cover every shortfall. That assumption just failed.

<details><summary>What capacity would cover either outcome?</summary>
<p>Of the three rules above, only always booking 6.5 million covers both outcomes every day. It needs 6.5 − 4 = AED 2.5 million more committed capacity. If the 1.5 million backup is guaranteed by the deadline, a fourth option is to reserve 6.5 − 1.5 = 5 million, requiring a one-million increase in the current line.</p>
<p>With three million of guaranteed backup even a low booking covers the delay. The warning rule still asks for 6.5 million on warning days, beyond the current four-million booking limit.</p>
</details>

<details><summary>Could the bank pledge a security to fill the gap?</summary>
<p>Suppose a lender accepts an unpledged AED 1 million security and lends 90% of its price. The 10% discount is a haircut. That releases 1,000,000 × 0.90 = AED 900,000, leaving 1.6 million of a 2.5 million gap. If the security already backs the first line or the lender cannot settle before 13:00, count zero additional cash at that hour.</p>
<p>A liquidity coverage ratio compares a stock of high-quality liquid assets to net cash outflows in a 30-day stress. Test the actual transfer time separately. A healthy month-long assessment alone cannot tell you which account is funded at 13:00.</p>
</details>

<details><summary>If the emergency fee fell to one basis point, would you still switch at 20%?</summary>
<p>The two mistakes now cost the same per dirham. Booking low costs 300 times the delay chance. Booking high costs 300 times the on-time chance. They tie when each is 50%, assuming the lender will always cover the gap.</p>
</details>

**What Treasury recommends.** For the payments alone, secure AED 6.5 million by 13:00. Rely on the capped backup only if its availability and timing are guaranteed. Check when the warning first reached the desk before using it to reduce a booking.

**Move on when** you can explain how two strategies can cost the same while only one needs emergency funding, and why R² cannot settle that choice. Leave the statistical details in the expandable checks for when you need them.

**Mental model.** R² compares squared errors with the mean, while MAE and RMSE put misses back into money. The price of each mistake and the cash actually available determine which amount to reserve.
