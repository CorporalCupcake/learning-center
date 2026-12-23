# Did the recommendation help?

A buyer likes homes near stations, sees Oak and books. Would they have booked anyway?

## Which homes get a chance?

From 2,000 homes keep 80 in budget and area. That’s **retrieval**. Order those by the buyer’s saved homes and show five. That’s **ranking**. A stale price can eliminate Oak before ranking.

With no history, ask preferences or show popular options. New homes and buyers both face this **cold start**. Nobody can reject a home they never saw.

## How much should one booking count?

Oak got one booking in two appearances. Pine got 40 in 100. To temper Oak’s 50%, give both a starting record of one booking and four passes. Oak becomes 2/7 ≈ 29%. Pine becomes 41/105 ≈ 39%.

For independent outcomes at a fixed rate, that starting assumption is a Beta(1,4) **prior**. Oak’s updated Beta(2,5) **posterior** describes uncertainty. Its mean predicts the next comparable appearance. Give the same 20% starting rate twenty appearances of weight and Oak drops to 5/22.

## Did showing Oak change behavior?

Randomly assign each buyer the new or old list across visits. Count everyone assigned, including non-clickers. Bookings of 45/500 versus 35/500 give a two-percentage-point gain. This is an **A/B test**.

If both groups compete for the last slot, consider assigning whole markets and measuring uncertainty across markets.

## Why ever show a less promising home?

Show only Pine and you never find out whether Oak’s low score was bad luck. Reserve one slot in ten for less familiar homes and you learn more, at the possible cost of bookings today. One in ten is a choice you can test. This tension is the **exploration–exploitation trade-off**.

A **bandit** learns from the immediate reward on the home you showed. Now suppose booking the last slot blocks a more valuable viewing tomorrow. The decision changes what you can do next. **Reinforcement learning** can learn a rule for choosing actions across these changing states. Compare its long-run results with a simple reservation policy.
