# Did the recommendation help?

A buyer books Oak after seeing it first. Would they have booked it without that recommendation? The answer matters when we choose which home gets the next scarce position.

Return to Oak Street, the listing. A buyer likes homes near stations, sees Oak and books. Would they have booked anyway?

## Which homes get a chance?

From 2,000 homes keep 80 in budget and area. That’s **retrieval**. Order those by the buyer’s saved homes and show five. That’s **ranking**. A stale price can eliminate Oak before ranking.

With no history, ask preferences or show popular options. New homes and buyers both face this **cold start**. Nobody can reject a home they never saw.

## How much should one booking count?

Oak got one booking in two appearances. Pine got 40 in 100. To temper Oak’s 50%, give both a starting record of one booking and four passes. These are imaginary starting counts. Oak gets (1 + 1) bookings in (2 + 5) appearances, or about 29%. Pine gets 41/105 ≈ 39%. The same five starting appearances weigh much more heavily against two observations than against a hundred.

## Why does Oak’s description change from (1, 4) to (2, 5)?

Read the first number as the weight for bookings and the second as the weight for passes. Oak’s two appearances supplied one of each. Add one to each starting weight to get (1 + 1, 4 + 1) = (2, 5). The total weight is seven. The mean rate is 2 ÷ 7, about 29%.

Suppose each comparable appearance has the same unknown booking chance and outcomes are independent given that chance. We use a family of distributions called **Beta** to describe how plausible each rate between zero and one is. Beta(1, 4) describes the uncertainty before observing these appearances, our **prior**. Beta(2, 5) describes it afterwards, our **posterior**. Its mean predicts the chance of a booking on the next comparable appearance.

The starting strength was our choice. Give the same 20% starting rate twenty appearances of weight. That means four bookings and sixteen passes. Adding Oak’s one of each gives five bookings in 22 appearances of total weight. The stronger starting assumption pulls the estimate closer to 20%.

## Did showing Oak change behavior?

Randomly assign each buyer the new or old list across visits. Count everyone assigned, including non-clickers. If 45 of 500 book on the new list and 35 of 500 on the old, the observed rates are 9% and 7%. The two-percentage-point difference estimates the gain from switching lists. Repeating the experiment could give a different estimate. This is an **A/B test**.

If both groups compete for the last slot, consider assigning whole markets and measuring uncertainty across markets.

A model estimating what usually happens can favour an already popular home. A decision about which home to promote needs the difference the promotion could make, together with what we give up by leaving another home out.

## Why ever show a less promising home?

Show only Pine and you never find out whether Oak’s low score was bad luck. Reserve one slot in ten for less familiar homes and you learn more, at the possible cost of bookings today. One in ten is a choice you can test. This tension is the **exploration–exploitation trade-off**.

A **bandit** learns from the immediate reward on the home you showed. Now suppose booking the last slot blocks a more valuable viewing tomorrow. The decision changes what you can do next. **Reinforcement learning** can learn a rule for choosing actions across these changing states. Compare its long-run results with a simple reservation policy.
