# Why did Oak appear twice?

The server saved Oak’s listing. The acknowledgment was lost, so the agency resent it and both copies appeared in the morning report.

## Which number identifies a repeat?

Put a database uniqueness constraint on `(listing ID, revision)`. It handles two workers trying to write at the same time. A repeat leaves the same result as one delivery, a property called **idempotence**. A new revision can still correct the area, and an old retry leaves the newer revision current.

## Which size belonged in the morning report?

The attic existed before nine, but you learned about it at 9:15. Store when a fact applied and when it became known. Use the latter to replay the report. Save the new revision and update the current pointer in one **transaction** so both changes succeed or fail together.

## Why are agents still waiting?

Of 100 requests, 95 took 0.2 seconds and five took ten. The mean is 0.69 seconds. The nearest-rank **99th percentile**, the 99th sorted value, is ten seconds. If a slow request spends nine seconds fetching sales and one second predicting, halving prediction time only saves half a second. Consider caching comparable sales with a rule to expire them when relevant data change.

## How do we try a new version?

In a **shadow test**, the new version builds a second list while agents use the old one. Compare gaps, missing records and times. To see how agents respond, give one branch the new list. Set a rollback trigger such as any duplicate and keep the old model, transformations and input schema together.

Watch for **drift**, a change in the input distribution. If typical area falls from 1,500 to 140 overnight, check for a switch from square feet to square metres before retraining.
