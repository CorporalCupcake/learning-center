# Did we check the right house?

Two questions about a call list sound almost the same. How often did a call help? How many of the mistakes did we find? To answer the second question we have to look beyond the calls we made.

Suppose five calls uncover three mistakes. An independent check of all 50 listings finds six in total, including those three.

## Three out of which five?

Three of five calls helped. That’s **precision**. We caught three of six mistakes. That’s **recall**. We used one call a day for five days. Replay those same days with a second daily slot. The additional calls uncover one more of the six mistakes.

| Daily review slots | Precision | Recall |
| --- | ---: | ---: |
| One | 3/5 = 60% | 3/6 = 50% |
| Two | 4/10 = 40% | 4/6 ≈ 67% |

Five extra calls buy one correction. If each call takes six minutes, the extra correction costs half an hour. That is worth it if the correction reliably saves an hour of later work. It may be a poor deal if the mistake takes two minutes to fix later.

## What would the old rule have found?

With five calls the baseline would have found two mistakes. Try more weeks before trusting a gain of one.

Train on January–March. Choose features and tree depth on April, the **validation set**. Reserve May for the final comparison, the **test set**. Tune on May and you’ll need a fresh test. Use only facts known each morning and count a repeated correction once.

## Can we believe a 70% score?

Suppose “70%” is meant to tell us the chance that the record is wrong. Across 100 comparable listings carrying that score we would expect roughly 70 errors. Only 40 contain errors. The model is overconfident. Checking probabilities against observed rates tests **calibration**. Halving every score preserves ranking but changes the odds used to justify extra calls.

## Why did Oak move down?

Change only Oak’s area from 1,500 to 1,800. At the earlier rate of $100 per square foot, the $30,000 jump shows how the model uses area. It can’t tell us what building an attic would earn.

Retrain without area and compare on the same later sales. That’s an **ablation**. If little changes, room count may carry similar information.
