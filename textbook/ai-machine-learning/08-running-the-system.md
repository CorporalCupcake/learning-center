# Why did Oak appear twice?

The server saved Oak’s listing but the receipt went missing. The agency resent it. Now Oak appears twice.

## Which number identifies a repeat?

The first message says “Oak, revision 7”. The second says exactly the same thing. Keep one copy. Tomorrow’s correction says “Oak, revision 8”. Keep that too. This is why we need both numbers. Allow only one row per `(listing ID, revision)`. A database uniqueness constraint enforces this even with simultaneous writes. Repeating a delivery now leaves the same result. That’s **idempotence**. Corrections get new revisions. Old retries must leave newer ones current.

## Which size belonged in the morning report?

The attic existed at nine. The correction arrived at 9:15. At 9:00 the system could use only 1,500 square feet. At 9:15 it could use 1,800. Save both the time a fact became true and the time the bank or agency learned it. Use the second to replay what agents knew. Save the revision and update the current pointer together so both succeed or fail. That’s a **transaction**.

## Why are agents still waiting?

Of 100 requests, 95 take 0.2 seconds and five take ten. The mean is 0.69 seconds. Sort them. The 99th value is ten seconds, the nearest-rank **99th percentile**.

If fetching sales takes nine seconds and predicting takes one, halving prediction saves just half a second. Cache comparable sales and expire them when data change.

## How do we try a new version?

Build a second list while agents keep using the first. This **shadow test** compares gaps, missing records and timing. Then trial one branch. Roll back on a duplicate. Keep the old model, transformations and input schema together.

If typical area falls from 1,500 to 140 overnight, check for a switch to square metres. That shift in input distribution is **drift**. Check units before retraining.
