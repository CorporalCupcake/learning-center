Prediction intervals, quantiles, asymmetric costs and intermittent demand
# How many places should we actually offer?

The office has a forecast. Now it has to commit staff and places. Why might we offer more than the predicted number of visits even when the forecast is accurate on average?

Suppose a new forecast for next Saturday is 22 visits and the office can offer 22 places. Are we finished?

Imagine five equally likely outcomes for visits, **16, 18, 22, 24 and 30**. These are invented possibilities to keep the arithmetic visible. Their average is 22. Twice in five, however, there will be more visitors than places.

## Why might an extra place be worth keeping?

An empty place costs one unit of staff time. Turning a visitor away costs four units in rebooking and disruption. First try 22 places.

When 16 turn up, six places go unused. When 30 arrive, eight people have to return, costing 8 × 4 = 32. Do the same for each possible Saturday.

| Places | 16 arrive | 18 | 22 | 24 | 30 | Average cost |
|---|---:|---:|---:|---:|---:|---:|
| 18 | 2 | 0 | 16 | 24 | 48 | 18 |
| 22 | 6 | 4 | 0 | 8 | 32 | 10 |
| 24 | 8 | 6 | 2 | 0 | 24 | 8 |
| 30 | 14 | 12 | 8 | 6 | 0 | 8 |

The mean was right. Using it as the staffing decision cost two extra units on average.

## Why do 24 and 30 tie?

At 24, one extra place sits empty in four outcomes. That adds one unit four times. In the remaining outcome it saves four units. The effects cancel. Every integer capacity from 24 through 30 has the same average cost here.

Each place is worth adding while the expected saving from fewer shortages outweighs the extra idle time. Imagine five equally likely Saturdays. An extra place can pay for four idle Saturdays if it prevents one shortage. The balance point is therefore four idle outcomes in five, or 4 ÷ (4 + 1) = 0.8. At least 80% of these outcomes fit into 24 places. That makes 24 the smallest **80th percentile** capacity.

This explains why a high **quantile** can be a better planning target than an average. With a different cost ratio, the target changes. If an entire extra shift must be booked at once, price the actual shift options directly.

## What would we ask the forecasting model to learn?

Suppose it learns to predict that 80th percentile. Missing by five on the low side gets a penalty of 0.8 × 5 = 4. Missing by five on the high side gets 0.2 × 5 = 1. Minimising this **pinball loss** gives the model the same four-to-one incentive as the office. We divided all costs by five, so the best choice stays the same.

## How is that different from an 80% range?

A one-sided 80th percentile leaves roughly 20% above the bound for a continuous forecast distribution. A central 80% **prediction interval** usually stretches from the 10th to the 90th percentile, leaving roughly 10% on each side. With a few discrete outcomes the attainable percentages can jump past the target.

Keep a log of forecast ranges and actual counts. If 40 of 50 land inside, coverage is 80%. Now suppose all ten misses happened on ten holiday weekends. The overall number is reassuring, but the range failed on every holiday. Check width, direction of misses and coverage by situation.

## What about a service nobody uses most days?

Suppose an accessibility shuttle gets no requests on eight days out of ten, then five requests on each remaining day. That averages one per day. A one-seat shuttle still leaves four people behind on each busy day.

Estimate the chance of any requests, 2 ÷ 10, and the number given a busy day, five. Multiplying recovers the average of one while the two separate pieces preserve the risk of a busy day. This is a simple approach to **intermittent demand**. A percentage miss that divides by actual requests breaks down on the eight zero days.

Keep the five possible Saturdays fixed and change only the cost of turning someone away. The forecast distribution stays the same. A different capacity can now minimise expected cost because the consequence of a shortage changed.

## Change the cost of turning someone away

If turning someone away and leaving a place empty each cost one unit, would you still offer 24 places? Use the same five possible Saturdays.

## Check your reasoning

The target becomes 1 ÷ (1 + 1) = 0.5, the median. At 22 places, the five costs are 6, 4, 0, 2 and 8, averaging 4. At 24 they are 8, 6, 2, 0 and 6, averaging 4.4. The visits did not change. The cost of guessing low did.
