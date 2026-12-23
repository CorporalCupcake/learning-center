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

Try a new home to learn, or show a favourite to win a click. That’s **exploration versus exploitation**. A **bandit** learns from immediate rewards. If bookings change tomorrow’s options, **reinforcement learning** can learn a policy across changing states. Compare with simply reserving some slots.
