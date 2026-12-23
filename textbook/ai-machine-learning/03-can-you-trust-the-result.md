# Did we check the right house?

Five calls uncover three mistakes. An independent check of all 50 listings finds six. Were the calls useful? How much did we miss?

## Three out of which five?

Three of five calls helped. That’s **precision**. We caught three of six mistakes. That’s **recall**. Try a second daily slot over the same five days.

| Daily review slots | Precision | Recall |
| --- | ---: | ---: |
| One | 3/5 = 60% | 3/6 = 50% |
| Two | 4/10 = 40% | 4/6 ≈ 67% |

Five extra calls buy one correction. Is that worth the time?

## What would the old rule have found?

With five calls the baseline would have found two mistakes. Try more weeks before trusting a gain of one.

Train on January–March. Choose features and tree depth on April, the **validation set**. Reserve May for the final comparison, the **test set**. Tune on May and you’ll need a fresh test. Use only facts known each morning and count a repeated correction once.

## Can we believe a 70% score?

Only 40 of 100 listings scored near 70% contain errors. The model is overconfident. Checking probabilities against observed rates tests **calibration**. Halving every score preserves ranking but changes the odds used to justify extra calls.

## Why did Oak move down?

Change only Oak’s area from 1,500 to 1,800. The $30,000 jump shows how the model uses area. It can’t tell us what building an attic would earn.

Retrain without area and compare on the same later sales. That’s an **ablation**. If little changes, room count may carry similar information.
