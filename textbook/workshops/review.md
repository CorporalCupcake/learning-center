Investigate selective labels in a model’s review queue
# What did the model miss outside the queue?

A listing classifier sends 100 of 10,000 listings for review. Reviewers confirm 20 issues. The team reports “we caught 20% of all issues”. Which part of the sentence can the model support?

## Reconstruct the denominator

Twenty of 100 reviewed listings had issues. That is the precision of this queue under the review process. The other 9,900 could contain additional issues.

Draw a simple random sample of 330 from the unflagged listings. Apply the same verification standard and outcome window. Suppose two more issues surface.

## Expand only the sample

Each sampled listing represents 9,900 ÷ 330 = 30 listings. Estimate 2 × 30 = 60 missed issues, then add the 20 already confirmed in the full queue. Estimated recall is 20 ÷ 80 = 25%.

This is a ratio estimate. The 60 is an estimate, not a count of verified cases. A sample containing one issue would suggest 30 missed and recall of 40%. Three issues would suggest 90 missed and recall near 18%. Those alternatives show sensitivity, not a statistical confidence interval.

## What if investigators chose the sample?

They chose 330 unusually large listings because those are easier to investigate. Could you still multiply by 30? Design a better audit with the same workload.

## Check your reasoning

Property size now affects selection. Divide listings into size bands, sample randomly within each band and record how many listings each sampled item represents. Estimate missed issues separately and add them. Keep unresolved cases visible, quantify uncertainty under that sampling design and report any differences in verification quality.
