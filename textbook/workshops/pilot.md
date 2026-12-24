Final assessment in model selection, evaluation and error analysis
# Which model should choose tomorrow’s listings?

Two models score the same 10,000 listings. Each can send 100 for verification. The lists overlap on 40 homes. Reviewers check every listing chosen by either model, without seeing which model selected it.

| Selected by | Listings | Confirmed errors |
|---|---:|---:|
| Both | 40 | 12 |
| A only | 60 | 8 |
| B only | 60 | 15 |

## What would you report before seeing the answers?

Calculate precision for each model. Can you also calculate recall? Then suppose the errors unique to A are harder to fix. How could that change your choice?

## Why do the shared homes cancel?

We reviewed 160 homes. A found 12 + 8 = 20 errors. B found 12 + 15 = 27. The two precisions are 20% and 27%. At equal capacity, B finds seven additional errors. You can also get that difference directly from 15 − 8.

The two models missed every error among the other 9,840 listings. We haven’t checked those, so we don’t know the total number of errors. Dividing by the 35 errors we saw would overstate recall if any error remained outside the lists.

## Would you change your choice?

Suppose fixing each A-only error saves 20 minutes and fixing each B-only error saves eight. The shared cases still cancel. A saves 8 × 20 = 160 minutes on its unique cases. B saves 15 × 8 = 120. If staff time is the objective and review costs match, A wins by 40 minutes.

## Build a test that could prove you wrong

Freeze both models and the selection budget. Save the exact input revisions. For each new day, compare both lists, verify their union and independently sample outside it. Track reviewer agreement and missing outcomes. Compare daily differences across many days, keeping repeat listings together when estimating uncertainty.

Before accepting the result, try one more change. Give each model 120 slots. You need the actual next twenty predictions from each model. Multiplying top-100 precision by 120 assumes that the lower-ranked homes are equally productive. Test that assumption.
