Investigate selective labels in a model’s review queue
# What did the model miss outside the queue?

The review queue tells us how often a flagged listing really needed attention. How could it tell us what we missed outside the queue? We need evidence from homes that never reached the reviewers.

Suppose a listing classifier sends 100 of 10,000 listings for review. Reviewers confirm 20 issues. The team reports “we caught 20% of all issues”. Which part of the sentence can the model support?

## Reconstruct the denominator

Twenty of 100 reviewed listings had issues. That is the precision of this queue under the review process. The other 9,900 could contain additional issues.

Draw a simple random sample of 330 from the unflagged listings. Apply the same verification standard and outcome window. Suppose two more issues surface.

## Expand only the sample

Every unflagged listing has the same chance of appearing in the sample. Each sampled listing represents 9,900 ÷ 330 = 30 listings. Estimate 2 × 30 = 60 missed issues, then add the 20 already confirmed in the full queue. Estimated recall is 20 ÷ 80 = 25%.

This is a ratio estimate. We verified only two issues outside the queue. The 60 comes from extending that result to all unflagged listings. A sample containing one issue would suggest 30 missed and recall of 40%. Three issues would suggest 90 missed and recall near 18%. Those alternatives show how much one extra discovery matters. Computing a confidence interval would require accounting for how the sample was drawn.

Keep the audited sample separate from the full unreviewed group. A count observed in the sample is evidence. The number inferred for the whole group is an estimate that depends on how you sampled.

## What if investigators chose the sample?

They chose 330 unusually large listings because those are easier to investigate. Could you still multiply by 30? Design a better audit with the same workload.

## Check your reasoning

Property size now affects selection. Divide listings into size bands, sample randomly within each band and record how many listings each sampled item represents. Estimate missed issues separately and add them. Keep unresolved cases visible, quantify uncertainty under that sampling design and report any differences in verification quality.
