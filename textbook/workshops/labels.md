Annotation, disagreement, sampling and label quality
# When do two reviewers mean the same thing by “wrong”?

Oak’s agent omitted an attic. A second reviewer says the attic cannot legally count as living space. Both saw the same picture. The spreadsheet now contains a yes and a no.

## Decide what you can actually verify

Separate “the photograph shows an attic” from “the record omits qualifying space under our measurement rule”. The first needs an image. The second needs the rule and evidence that the space qualifies. Write examples for yes, no and insufficient evidence. This is an **annotation guide**.

Have reviewers work independently before seeing each other’s choices. Keep the original votes, evidence and the final decision from a reviewer who resolves disagreements.

## Eight matches out of ten sounds good

| First reviewer | Second says yes | Second says no |
|---|---:|---:|
| Yes | 1 | 1 |
| No | 1 | 7 |

They agree on 8 of 10. Both say yes twice. If their votes were independent at those rates, the expected agreement would be 0.2 × 0.2 + 0.8 × 0.8 = 0.68.

The extra agreement is 0.12 out of a possible 0.32. Dividing gives **Cohen’s kappa** of 0.375. Ten reviews are too few for a stable conclusion. Read the two disputes. High agreement can also hide a shared misunderstanding.

## Would you label only uncertain predictions?

With a tight budget, which homes should you send for extra review? Where will the final performance estimate come from?

## Check your reasoning

Selecting uncertain or informative examples for training is **active learning**. Keep a separate representative audit sample. The difficult homes you chose on purpose cannot by themselves tell you the ordinary error rate. Leave unresolved labels explicit.
