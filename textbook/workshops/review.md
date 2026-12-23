Investigate selective labels in a bank’s review queue
# What did the bank miss outside the queue?

A fictional bank sends 100 of 10,000 payments for review. Reviewers confirm 20 issues. The team reports “we caught 20% of all issues”. Which part of the sentence can the bank support?

## Reconstruct the denominator

Twenty of 100 reviewed payments had issues. That is the precision of this queue under the review process. The other 9,900 could contain additional issues.

Draw a simple random sample of 330 from the unflagged payments. Apply the same verification standard and outcome window. Suppose two more issues surface.

## Expand only the sample

Each sampled payment represents 9,900 ÷ 330 = 30 payments. Estimate 2 × 30 = 60 missed issues, then add the 20 already confirmed in the full queue. Estimated recall is 20 ÷ 80 = 25%.

This is a ratio estimate. The 60 is an estimate, not a count of verified cases. A sample containing one issue would suggest 30 missed and recall of 40%. Three issues would suggest 90 missed and recall near 18%. Those alternatives show sensitivity, not a statistical confidence interval.

## What if investigators chose the sample?

They chose 330 unusually large payments because those are easier to investigate. Could you still multiply by 30? Design a better audit with the same workload.

## Check your reasoning

Size now affects selection. Divide payments into size bands, sample randomly within each band and record how many payments each sampled item represents. Estimate missed issues separately and add them. Keep unresolved cases visible, quantify uncertainty under that sampling design and report any differences in verification quality.
