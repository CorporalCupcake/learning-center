Time series from scratch • Read trend, seasonality, lags, gaps and autocorrelation
# What disappears when you shuffle the dates?

Go back to the Friday before Oak’s fifth Saturday. Below are two possible histories containing exactly the same visit counts. Read each from oldest to newest. Could a forecast tell them apart if we only gave it the average?

| Record | First Saturday | Second | Third | Fourth |
|---|---:|---:|---:|---:|
| A | 18 | 20 | 22 | 24 |
| B | 24 | 18 | 22 | 20 |

Both rows average 21. They even contain the same four numbers. Would you make the same guess for next Saturday?

In A you could try adding two to 24, giving 26. In B you’d have a hard time defending that rule. Sorting B from smallest to largest would manufacture a pattern that never happened.

A **time series** pairs each observation with a time. The order and the spacing between observations carry information. Oak’s records follow A.

## Is business growing or is it just Saturday?

Now open the daily log. Each cell counts completed visits during a whole day.

| Week | Sun | Mon | Tue | Wed | Thu | Fri | Sat |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 7 | 8 | 7 | 9 | 10 | 6 | 18 |
| 2 | 9 | 10 | 9 | 11 | 12 | 8 | 20 |
| 3 | 11 | 12 | 11 | 13 | 14 | 10 | 22 |
| 4 | 13 | 14 | 13 | 15 | 16 | 12 | 24 |

Friday to Saturday in week four gives a rise of twelve. Did the office suddenly become twice as popular? Check the earlier Fridays. The same twelve-visit jump happened every week.

The repeating pattern tied to the calendar is **seasonality**. The slower movement underneath it is the **trend**. Compare Saturday with the previous Saturday and the increase is only two. The same two-visit rise appears for every weekday here. I chose unusually tidy counts to make the two effects easy to separate.

One way to explain the 24 is to start from week one’s Friday count of six, add six for the three weeks of growth and add twelve for Saturday. Using Friday as our reference was a choice. Starting from the first Saturday gives 18 + 6 instead. The prediction stays the same when we change the bookkeeping consistently.

## Why would yesterday be a worse clue than last week?

At the end of Friday, look back from the Saturday you want to predict. Yesterday’s value is one daily step back. Last Saturday’s value is seven daily steps back. Those are **lag 1** and **lag 7**. Keep only Saturdays and last Saturday becomes lag 1 because one row now represents a week.

To see whether a seven-day relationship holds, make pairs. Week one’s Sunday 7 goes with week two’s Sunday 9. Monday 8 goes with 10. Continue for all 21 pairs. Every second value equals the first plus two.

A plot of those pairs would fall exactly on a rising line. The ordinary correlation between these two columns is +1. Comparing a series with its own shifted values is **autocorrelation**. Some software instead centres both columns on the full-series mean and uses a common denominator across lags, so the reported sample autocorrelation can differ.

Does that prove a seven-day cycle? A straight upward trend alone could give the same correlation. Look at the repeating Friday-to-Saturday jump as well. To ask what last Saturday adds after accounting for the six intervening days, compare predictions with and without that older observation. The linear relationship left after removing the intervening lags from both sides is **partial autocorrelation**. Four weeks leave very little evidence for estimating that reliably.

## Which change should we try to predict?

Subtract each day’s value from the value seven days later. Every result in this log is +2. This is **seasonal differencing**. If we predict another +2, add it back to last Saturday’s 24 to get 26.

The original level keeps rising. The changes look stable. Many forecasting methods are easier to fit when the average and spread stay steady and relationships depend on the gap between dates. That is the idea behind **weak stationarity**. Four neat weeks can illustrate it. They cannot establish that the pattern will continue.

## What if the office never sent Friday’s file?

An empty record might mean the office closed, the counter failed or the file arrived late. Record zero only when you know there were zero visits. Keep the date in the calendar either way. Deleting it shifts the row positions and can turn a seven-row lookup into an eight-day gap.

A sort by visit count preserves frequencies and loses which number followed which. A forecast that needs last week’s value can no longer recover its input. A rule using only the average can still run.

## Make a forecast before looking ahead

It’s Friday evening in week five. Today’s count is 12. Hold the Saturday result aside until you’ve made all three predictions. Last Saturday had 24 visits. What would you guess using yesterday, the same weekday last week and the weekly increase? Write down all three.

## Check your reasoning

The guesses are 12, 24 and 26. Saturday actually brings 20. Their absolute misses are 8, 4 and 6. Repeating last Saturday wins this round. The weekly growth rule looked perfect until we needed it. We’ll keep that surprise in the record when we compare the rules over several weeks.
