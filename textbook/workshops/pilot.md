Final assessment in model selection, evaluation and error analysis
# Which model should choose tomorrow’s listings?

Two analysts can reconstruct yesterday’s result perfectly and prefer different lists for tomorrow. Does the branch want the largest number of confirmed corrections or the largest amount of work saved?

Two models score the same 10,000 listings. Each can send 100 for verification. The lists overlap on 40 homes. Reviewers check every listing chosen by either model, without seeing which model selected it.

| Selected by | Listings | Confirmed errors |
|---|---:|---:|
| Both | 40 | 12 |
| A only | 60 | 8 |
| B only | 60 | 15 |

## What can the checked homes tell us?

Calculate precision for each model. Can you also calculate recall? Then suppose each correction unique to A saves more time. How could that change your choice?

## Why do the shared homes cancel?

The 40 shared homes count once in the workload. Reviewing 40 + 60 + 60 means 160 checks. A found 12 + 8 = 20 errors. B found 12 + 15 = 27. The two precisions are 20% and 27%. At equal capacity, B finds seven additional errors. You can also get that difference directly from 15 − 8.

Neither model selected any of the other 9,840 listings. We haven’t checked those, so we don’t know the total number of errors. Dividing by the 35 errors we saw would overstate recall if any error remained outside the lists.

## Would you change your choice?

Suppose fixing each A-only error saves 20 minutes and fixing each B-only error saves eight. The shared cases still cancel. A saves 8 × 20 = 160 minutes on its unique cases. B saves 15 × 8 = 120. If staff time is the objective and review costs match, A wins by 40 minutes.

## Build a test that could prove you wrong

Freeze both models and the selection budget. Save the exact input revisions. For each new day, compare both lists, verify their union and independently sample outside it. Track reviewer agreement and missing outcomes. Compare daily differences across many days, keeping repeat listings together when estimating uncertainty.

Check the shared listings once. Their outcomes belong to both methods when you score each list. Investigating the difference between the two lists then means following the homes chosen by only one method.

## What if we can check twenty more listings?

Give each model 120 slots. Suppose the next twenty listings contain nine confirmed errors for A and one for B. If our goal is to find the most errors, which model should we use now? Could we have worked that out from the first hundred?

## Check your reasoning

A now finds 20 + 9 = 29 errors. B finds 27 + 1 = 28. The extra slots reverse the order. Multiplying the original precision by 120 would have assumed that the next twenty were as productive as the first hundred. We needed the actual next choices and their verified outcomes.

At the start of the course we could make one call. The question is still which listing to check next. Now we can say how the answer depends on the time available, the value of a correction and the evidence we have about the records we skipped.
