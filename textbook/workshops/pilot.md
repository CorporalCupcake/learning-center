End-to-end assessment with a decision memo and worked review
# Would you approve the new queue?

You have one page to advise a fictional bank. A new model and the old rule each nominate 100 payments for extra review. During a historical replay, independent reviewers check the union of both lists. Forty nominations overlap.

| Nominated by | Payments | Confirmed issues |
|---|---:|---:|
| Both | 40 | 12 |
| Old rule only | 60 | 8 |
| Model only | 60 | 15 |

Review costs 6 per payment. Resolving an issue in time would save 120 on average. The estimate comes from another branch. Some outcomes arrive 30 days late.

## Write your recommendation first

1. Calculate the gain at equal capacity. Explain why this table cannot tell you the recall of either system.
2. Name two ways the apparent gain could disappear. Specify what data would settle each one.
3. Propose a limited comparison, a pause condition, an accountable owner and a fallback.
4. Decide whether the evidence warrants replacing the old rule. Say what would change your mind.

## Check the numbers

The union contains 160 payments. The old rule catches 12 + 8 = 20 issues and the model catches 12 + 15 = 27. The same 100 reviews cost 600 under each rule. If every confirmed issue can be resolved in time at the assumed value, the estimated gain is 7 × 120 = 840 per batch before extra system costs.

The 12 shared issues cancel when comparing the lists. Payments on neither list remain unchecked. Even a perfect review of the union leaves the recall denominator unknown.

## Stress the decision

Suppose the eight old-only issues are individually worth 200 and the fifteen model-only issues are worth 80. Replacing one group with the other loses 400 per batch. A higher count can reduce value. Compare realised outcomes by type and wait for equally mature labels before drawing conclusions.

## One defensible memo

Keep the existing process in charge during a limited parallel run. Give Payments Operations responsibility for the queue. Save timestamped inputs, both ranked lists, the data and model versions, reviewer decisions and costs. Verify a random sample outside the union. Compare repeated days at equal capacity and inspect delays and customer impact by segment.

If required inputs arrive late or a review limit is breached, pause the new process and verify the old queue still works. Reconsider expansion after the last outcome window closes, independent review confirms the comparison, and the team demonstrates positive net value within the agreed customer and risk limits.

## Defend it on fresh numbers

A director offers 120 reviews. You have results only for the top 100. The next step is to obtain both rankings through position 120 and verify the extra nominations. Multiplying the top-100 precision by 120 would assume that the next twenty payments are equally productive.
