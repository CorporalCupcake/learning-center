# Did the recommendation help?

Two buyers open the app. One has saved five homes near the station. The other has just signed up. Both see Oak. Only the first buyer books a viewing.

Would that buyer have booked Oak anyway?

## Which homes get a chance?

Start with 2,000 homes. Keep the 80 that meet the buyer’s budget and location requirements. Order those by how closely they resemble the buyer’s saved homes. Show five.

Finding the candidates is **retrieval**. Putting them in order is **ranking**. Even a perfect ordering can’t rescue Oak if the first step discarded it because of an outdated price.

For the new buyer, ask about travel time or start with popular homes. Having little history to work with is the **cold-start problem**. A home nobody has seen also has little history. Treating every unseen home as a rejection will keep it buried.

## How much should one booking count?

Oak gets one booking from its first two appearances. Pine gets 40 from 100. Would you put Oak first on the strength of 50% versus 40%?

Similar listings usually get about one booking per five appearances. Suppose you give that experience the weight of one booking and four passes. Add Oak’s results. You now have two bookings and five passes, giving 2/7, about 29%. Pine gets 41/105, about 39%.

The starting belief is a **prior**. With a Beta(1, 4) prior and independent yes-or-no outcomes at a fixed rate, Oak’s updated distribution is Beta(2, 5). This **posterior** describes uncertainty about the rate. Its mean gives the chance of a booking on the next comparable appearance.

The five appearances’ worth of weight were our choice. Give the same starting rate twenty appearances of weight and Oak falls to 5/22. Sparse evidence makes that choice matter.

## Did showing Oak change behavior?

People who save station homes already like Oak. Compare similar opportunities by randomly assigning eligible buyers to the current list or the new one. Keep each buyer in the same group across visits.

Suppose 45 of 500 buyers book with the new list and 35 of 500 with the old. That’s 9% versus 7%, an estimated increase of two percentage points. Random assignment makes this an **A/B test**. Count everyone assigned, including people who never clicked. Selecting only clickers would undo the fair comparison.

What if both groups compete for the same last viewing slot? A booking in one group can prevent one in the other. Consider assigning separate markets and assessing uncertainty across markets.

## Why ever show a less promising home?

A new listing might be excellent. Giving it occasional exposure teaches us something. Spending that space on a proven favorite earns a more predictable return. Choosing between learning and using what we know is the **exploration–exploitation trade-off**.

If the only reward is the next click, this can be a **bandit** problem. If a booking consumes a scarce slot and changes tomorrow’s choices, track remaining slots too. A system that learns a rule for acting in each situation to improve rewards over time is doing **reinforcement learning**. A useful first comparison is a simple rule that reserves a few slots for later buyers.
