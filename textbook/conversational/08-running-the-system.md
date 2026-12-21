# Why did Oak appear twice?

At 8:55 the agency sends Oak’s listing. The server saves it, but the acknowledgment gets lost. At 8:56 the agency sends the same record again. At nine, both copies occupy the top of the review list.

## Which number identifies a repeat?

Use the pair “Oak, revision 1” to identify the incoming record. Have the database enforce uniqueness on that pair. Two workers can both look for a copy and find nothing before either saves it. Letting the database enforce the rule closes that gap.

A repeat now leaves the same stored result as one delivery. That property is **idempotence**.

At 9:15 the corrected floor area arrives as revision 2. Keep it. If you used only the listing ID to discard repeats, you’d lose the correction. If an old copy of revision 1 arrives at noon, keep revision 2 as the current version.

## Which size belonged in the morning report?

The attic has existed for years. We only learned about it at 9:15. Save both when the fact applied and when the system learned it. Replaying the nine o’clock list requires the second time.

Suppose the corrected record saves, then the service stops before it updates the current revision. Readers see inconsistent answers. Put the two changes in one **transaction** so they succeed or fail together.

## Why are agents still waiting?

Price 100 requests. Ninety-five take 0.2 seconds each. Five take ten seconds each. The average is 0.69 seconds, yet five people waited long enough to try again.

Sort those times. The 99th value is ten seconds. That’s the **99th percentile** using the nearest-rank convention. It exposes the slow requests hidden by the average.

Break down a slow request. If nine seconds went into fetching comparable sales, cutting the model’s one second in half still leaves a 9.5-second wait. Start by checking the lookup. Reusing recent results can help, provided the stored answer expires when a relevant sale changes.

## How do we try a new version?

Let the new version quietly produce a second list while agents keep using the current one. Compare missing records, gaps and processing times. Running alongside the live system this way is **shadow testing**. It can’t tell us how people respond to a list they never see.

Then give one branch the new version. Agree beforehand when to switch back, for example if any listing appears twice. Keep the previous model, its input transformations and its expected fields together so you can restore a working combination.

Watch the incoming sizes too. If the typical value falls from 1,500 to 140 overnight, check whether the supplier switched to square metres. A shift in the input distribution is **drift**. Retraining immediately would hide a unit error that a conversion could fix.
