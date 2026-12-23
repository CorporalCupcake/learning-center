# Did the recommendation help?

A buyer who likes station homes sees Oak and books. Would they have booked anyway?

## Which homes get a chance?

Filter 2,000 homes down to 80 within budget and location. That’s **retrieval**. Order those 80 using the buyer’s saved homes and show five. That’s **ranking**. A stale price can exclude Oak before ranking starts.

For a new buyer, ask for preferences or show popular homes. This is **cold start**. New listings have the same problem. A missing impression gives you no evidence of rejection.

## How much should one booking count?

Oak has 1 booking in 2 appearances. Pine has 40 in 100. Start both with a **prior** of one booking and four passes, matching a typical rate of 20%. Oak now estimates 2/7 ≈ 29% and Pine 41/105 ≈ 39%.

With independent outcomes at a fixed rate, Oak’s Beta(1, 4) prior updates to a Beta(2, 5) **posterior**. This distribution describes uncertainty about the rate and its mean predicts the next comparable appearance. Give the same prior rate the weight of 20 appearances and Oak falls to 5/22. Prior strength matters most when data are sparse.

## Did showing Oak change behavior?

Run an **A/B test**. Randomly assign eligible buyers to the current or new list and keep assignment fixed across visits. Count all assigned buyers. If 45/500 book on the new list and 35/500 on the old, the estimated gain is two percentage points. Counting only clickers would break the comparison.

If the groups compete for the last slot, one buyer’s booking can affect the other group. Consider assigning whole markets and measuring uncertainty across markets.

## Why ever show a less promising home?

Give a new home exposure to learn how it performs, or use the slot on a known favorite. That’s the **exploration–exploitation trade-off**. A **bandit** can handle a next-click reward. If bookings change tomorrow’s available slots, **reinforcement learning** can learn a policy over those changing states. Compare it with a simple rule that holds some slots for later.
