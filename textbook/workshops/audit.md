An independent evaluation with a fixed review budget
# Could a worse average score be a better call list?

A score can send the right listings to the front of a queue while overstating every listing’s risk. Could the team make better calls with the worse probability estimates?

Each morning you can call two agents. Read down each score column and pick its two highest entries before looking at the last column. Both models score the same six listings. A later independent review verifies every outcome.

| Listing | Score A | Score B | Error? |
|---|---:|---:|---|
| Oak | .95 | .61 | Yes |
| Pine | .85 | .10 | No |
| Elm | .80 | .60 | Yes |
| Ash | .05 | .59 | No |
| Fir | .02 | .58 | No |
| Palm | .01 | .57 | No |

## Freeze the decision before scoring the results

A selects Oak and Pine. B selects Oak and Elm. Under a two-call budget B catches both errors. If calls cost $5 and each correction saves $40, both lists cost $10. A returns $40 − $10 = $30 and B returns $80 − $10 = $70. These are illustrative values, assuming corrections actually follow each successful call.

## What if we need reliable probabilities too?

Record 1 for an error and 0 otherwise. Square each difference between a score and that result and average the six squares. This is the **Brier score**. Lower is better.

For A the sum is 0.0025 + 0.7225 + 0.04 + 0.0025 + 0.0004 + 0.0001 = 0.7680. For B it is 0.1521 + 0.01 + 0.16 + 0.3481 + 0.3364 + 0.3249 = 1.3315. Divide both totals by six. The scores are about 0.128 and 0.222. A wins on average squared probability error. B wins where the two calls happen.

Double every small score while keeping their order and all scores below one. A fixed number of calls selects the same homes. A fixed score threshold may select more. Name the decision rule before deciding whether the change matters.

## Change the policy

Call everyone scoring at least .55. Which model fits two slots? What should the evaluation report?

## Check your reasoning

A produces three calls and B five. Neither policy fits. State the operating limit, record a tie rule, report value across many mornings and separate ranking quality from probability quality. One morning is a debugging exercise, not enough evidence for rollout.
