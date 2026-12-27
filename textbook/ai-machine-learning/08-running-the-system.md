# Why did Oak appear twice?

A request to save Oak gets no reply. Has the service done nothing, or did it finish the work and lose the reply? A second request has to be safe under both explanations.

Suppose the server saved Oak’s listing but the receipt went missing. The agency resent the listing and the server added a second copy.

## Which number identifies a repeat?

The first message says “Oak, revision 7”. The second says exactly the same thing. Compare the contents. If the same revision carries conflicting prices, pause for a check. Here the contents match, so keep one copy. Tomorrow’s correction says “Oak, revision 8”. Keep that too. The listing identifier tells us which home changed. The revision number tells us which version we received. Allow only one row per `(listing ID, revision)`. A database uniqueness constraint enforces this even with simultaneous writes. Repeating a delivery now leaves the same result. That’s **idempotence**. Corrections get new revisions. Old retries must leave newer ones current.

## Which size belonged in the morning report?

The attic existed at nine. The correction arrived at 9:15. At 9:00 the system could use only 1,500 square feet. At 9:15 it could use 1,800. Save both the time a fact became true and the time the agency learned it. Use the second to replay what agents knew. Save the revision and update the current pointer together so both succeed or fail. That’s a **transaction**.

## Why are agents still waiting?

Of 100 requests, 95 take 0.2 seconds and five take ten. The total wait is 95 × 0.2 + 5 × 10 = 69 seconds. Divide by 100 and the mean is 0.69 seconds. A person waiting ten seconds experiences a very different service. Sort the 100 waits from fastest to slowest. Positions 1 through 95 take 0.2 seconds. Positions 96 through 100 take ten. The 99th value therefore falls in the slow group. This is the nearest-rank **99th percentile**. The average helps us count total waiting time, while the percentile tells us about the experience of a slow request.

If fetching sales takes nine seconds and predicting takes one, halving prediction saves just half a second. Cache comparable sales and expire them when data change.

Read the records in time order. One user intention can generate several requests. Keep the identifier of the intended change separate from the identifiers of individual attempts so two attempts can end in one saved listing.

## How do we try a new version?

Build a second list while agents keep using the first. This **shadow test** compares gaps, missing records and timing. Then trial one branch. Roll back on a duplicate. Keep the old model, transformations and input schema together.

If typical area falls from 1,500 to 140 overnight, check for a switch to square metres. That shift in input distribution is **drift**. Check units before retraining.
