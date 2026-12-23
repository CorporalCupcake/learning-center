An independent evaluation with a fixed review budget
# Could a worse average score be a better call list?

Each morning you can call two agents. Both models score the same six listings. A later independent review verifies every outcome.

| Listing | Score A | Score B | Error? |
|---|---:|---:|---|
| Oak | .95 | .61 | Yes |
| Pine | .85 | .10 | No |
| Elm | .80 | .60 | Yes |
| Ash | .05 | .59 | No |
| Fir | .02 | .58 | No |
| Palm | .01 | .57 | No |

## Freeze the decision before scoring the results

A selects Oak and Pine. B selects Oak and Elm. Under a two-call budget B catches both errors. If calls cost 5 and each correction saves 40, the net values are 30 and 70. These are illustrative values, assuming corrections actually follow each successful call.

## What if we need reliable probabilities too?

Record 1 for an error and 0 otherwise. Square each difference between a score and that result and average the six squares. This is the **Brier score**. Lower is better.

For A the sum is 0.0025 + 0.7225 + 0.04 + 0.0025 + 0.0004 + 0.0001 = 0.7681. For B it is 0.1521 + 0.01 + 0.16 + 0.3481 + 0.3364 + 0.3249 = 1.3315. A wins on average squared probability error. B wins where the two calls happen.

## Change the policy

Call everyone scoring at least .55. Which model fits two slots? What should the evaluation report?

## Check your reasoning

A produces three calls and B five. Neither policy fits. State the operating limit, record a tie rule, report value across many mornings and separate ranking quality from probability quality. One morning is a debugging exercise, not enough evidence for rollout.
