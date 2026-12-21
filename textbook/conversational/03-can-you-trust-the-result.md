# Did we check the right house?

It’s Friday. The new model put Oak at the top of Monday’s list. The agent found the missing attic. On Tuesday the biggest gap turned out to be a perfectly ordinary home with a river view.

By the end of the week, three of the five calls had uncovered mistakes. Is that good?

## Three out of which five?

The agent checked five listings and found three mistakes. So 60% of the calls paid off. That fraction is **precision**.

A colleague checks all 50 listings independently and finds six mistakes in total. We caught three of those six, or 50%. That fraction is **recall**. Without the second review we wouldn’t know how many we missed.

Give the agent a second slot each day. Suppose the extra five calls uncover one more mistake. Now four of ten calls pay off, and we catch four of six mistakes. Precision falls to 40% while recall rises to about 67%.

Which schedule would you choose? The second costs five more calls for one more correction. The answer depends on the cost of a missed mistake and what the agent could have done with that time.

## What would the old rule have found?

Use the full audit to check both lists. Suppose the old rule would have found two mistakes in five calls. The new one found three. That’s one extra correction this week. Before promising one every week, try more weeks.

Train on January through March. Use April to choose the tree depth and which fields to include. Save May for one final comparison. April is the **validation set**. May is the **test set**. If you keep changing the model after looking at May, you’ll need a fresh month for that final comparison.

Rebuild each morning from the data available then. If the same listing appears every day, count the correction once. Five copies of Oak could otherwise make a single success look like a perfect week.

## Can we believe a 70% score?

Collect 100 listings that the system put near a 70% chance of an error. Ask a reviewer to check them all. If only 40 have mistakes, the system sounds too sure. Checking whether the promised frequency matches what happens is called checking **calibration**.

One slot gives us a reason to care about order. Paying for an extra review gives us a reason to care about the actual probability. A model could rank every case in the same order after you halve its scores.

## Why did Oak move down?

Run the saved model twice. Change only the floor area from 1,500 to 1,800. If the estimate rises by $30,000, you’ve explained how the model responded to the correction. The attic was there all along. You learned nothing about what building an attic would earn a seller.

Now retrain without the area field and compare the two versions on the same later listings. Removing one ingredient to measure its contribution is an **ablation**. If performance barely moves, check whether another field, such as room count, is doing much the same job.

What if the strongest clue to a missing room is sitting in a photograph?
