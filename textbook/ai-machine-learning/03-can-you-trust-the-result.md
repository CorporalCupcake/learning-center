# Did we check the right house?

The agent made five calls and found three mistakes. An independent audit of all 50 listings found six mistakes in total.

## Three out of which five?

| Daily review slots | Useful calls out of all calls (precision) | Mistakes found out of all mistakes (recall) |
| --- | ---: | ---: |
| One | 3/5 = 60% | 3/6 = 50% |
| Two | 4/10 = 40% | 4/6 ≈ 67% |

The full audit tells you how many mistakes you missed. A second slot buys one more correction for five more calls. Decide whether that trade is worth the time.

## What would the old rule have found?

On the same week and budget the baseline would have found two mistakes, so the new rule found one more. Try more weeks before treating that gain as typical.

Train on January–March, use April’s **validation set** to choose tree depth and features, and save May as the **test set** for the final comparison. Tuning on May means you need a fresh test period. Replay each morning with the data available then and count a repeated listing’s correction once.

## Can we believe a 70% score?

Audit 100 listings scored near a 70% chance of error. If only 40 contain mistakes, the scores are overconfident. **Calibration** checks whether predicted probabilities match observed frequencies. Halving every score preserves the ranking but changes the probabilities you’d use to justify paying for an extra review.

## Why did Oak move down?

Change only the area from 1,500 to 1,800 in the saved model. A $30,000 jump tells you how the model used the corrected input. It gives no estimate of what building an attic would earn.

Retrain without the area field and compare on the same later homes. This **ablation** tests the field’s contribution. If results barely change, check whether another input such as room count supplies similar information.
