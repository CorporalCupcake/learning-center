# The weekend bank

**[Start with Workshop 01 · Can the bank pay on Saturday?](01-treasury/01-fund-the-weekend.ipynb)**

**Workshops 01–04 are reading cases.** [Open the first case on GitHub](https://github.com/CorporalCupcake/learning-center/blob/main/integrated/01-treasury/01-fund-the-weekend.ipynb) and follow the Next links. You need no installation, code or saved answers. Follow one bank through a payment, a funding forecast, a loan and a hedge. Each case shows the calculation and the decision. Open the extra questions only when they help.

**Workshops 05–20 are hands-on.** Build and test a payment model, an evidence assistant and a quantum proposal. The final project gives you a different desk, fresh data and responsibility for an experiment.

Plan for roughly **45–75 minutes per hands-on workshop**, including your own attempt. At three workshops a week, that’s about seven weeks. Treat this as a planning estimate. If you can pass a check unaided and explain the business consequence, move on.

## Set up Jupyter at Workshop 05

Download and extract [the main course](https://github.com/CorporalCupcake/learning-center/raw/main/integrated/weekend-bank.zip) or open `integrated/` in the Git checkout. Keep the five project folders and `resources/` together. Start a terminal in this folder. With Python 3.12 installed on macOS or Linux, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 02-payment-ai/05-build-the-review-queue.ipynb
```

On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell before the two `python -m` commands. With uv you can use `uv venv --python 3.12` and `uv pip install -r requirements.txt` followed by `uv run --no-project jupyter lab 02-payment-ai/05-build-the-review-queue.ipynb`.

The hands-on workshops use local, synthetic data and Python’s standard library. Only Jupyter and its kernel need installing. Run the first setup cell in each hands-on notebook, even if it appears collapsed. The course works offline after installation. Optional sources and reference links need a connection.

## What to work through

| Project | Workshops in order | Decision to understand |
|---|---|---|
| 1 · Fund the weekend | [01 Settlement](01-treasury/01-fund-the-weekend.ipynb) · [02 Forecasting and R²](01-treasury/02-forecast-the-draw.ipynb) · [03 Credit](01-treasury/03-price-a-credit-bridge.ipynb) · [04 Hedging](01-treasury/04-hedge-the-balance-sheet.ipynb) | A liquidity line and hedge that survive two rate shocks |
| 2 · Spend six reviews well | [05 Data exploration and review metrics](02-payment-ai/05-build-the-review-queue.ipynb) · [06 Trees, overfitting and calibration](02-payment-ai/06-train-a-risk-model.ipynb) · [07 Experiments and uncertainty](02-payment-ai/07-test-the-intervention.ipynb) · [08 Monitoring](02-payment-ai/08-run-a-shadow-trial.ipynb) | Whether to roll out a model with mixed evidence across customer groups |
| 3 · Build an evidence assistant | [09 Retrieval](03-evidence-agent/09-retrieve-the-right-clause.ipynb) · [10 Attention and evidence](03-evidence-agent/10-check-the-draft.ipynb) · [11 Agent controls](03-evidence-agent/11-bound-the-agent.ipynb) · [12 Evaluation](03-evidence-agent/12-decide-on-assistance.ipynb) | Whether assisted review saves enough time without unsafe answers |
| 4 · Challenge a quantum proposal | [13 Gates, measurement and noise](04-quantum/13-read-a-quantum-state.ipynb) · [14 CNOT, SWAP and digital-analog control](04-quantum/14-search-feasible-schedules.ipynb) · [15 Pricing and error mitigation](04-quantum/15-estimate-a-payoff.ipynb) · [16 Analog pulses and hybrid scheduling](04-quantum/16-audit-a-quantum-claim.ipynb) | Which claim survives a fair classical comparison, including failures and costs |
| 5 · Lead an independent investigation | [17 Scouting](05-research-pilot/17-select-an-opportunity.ipynb) · [18 Correlation and funding policy](05-research-pilot/18-build-a-challenger.ipynb) · [19 Independent replay](05-research-pilot/19-replay-the-stress.ipynb) · [20 Investment decision](05-research-pilot/20-defend-the-roadmap.ipynb) | A research brief, technology watchlist and 90-day roadmap |

## Which statistic answers my question?

Use this as a lookup when you read a supplier’s report. These exercises are part of the projects.

| Question | Where to find it | What to check |
|---|---|---|
| How good is the cash forecast? | [02 · Forecasting](01-treasury/02-forecast-the-draw.ipynb) | Compare mean and median, spread, linear regression, MAE, RMSE and R² on later days |
| Can we trust the sample? | [05 · Alert data](02-payment-ai/05-build-the-review-queue.ipynb) | Check duplicate IDs, missing values, outliers, quartiles and a histogram by segment |
| What does a flag mean? | [05 · Screening](02-payment-ai/05-build-the-review-queue.ipynb) and [06 · Scoring](02-payment-ai/06-train-a-risk-model.ipynb) | Use base rates, precision, recall and F1 for the queue, then check probability calibration |
| Did the intervention make a difference? | [07 · Paired trial](02-payment-ai/07-test-the-intervention.ipynb) and [08 · Monitoring](02-payment-ai/08-run-a-shadow-trial.ipynb) | Check effect size, standard error, confidence intervals, p-values, power and changes in the group mix |
| Does a high correlation mean the desk is covered? | [18 · Funding policy](05-research-pilot/18-build-a-challenger.ipynb) | Compare Pearson correlation and R² with actual cost and the largest shortfall |

## Keep the right level of detail

1. **Predict first.** Pause before the next calculation and say what you think will happen.
2. **Change one assumption.** In Workshops 01–04 follow the comparisons in the tables. From Workshop 05, run the example and try a different cutoff, delay, input or cost. Explain what changed and which decision it affects.
3. **Use the stopping point.** Each notebook includes a “Move on when” check and a short mental model. If a detail has taken 15 minutes, use the worked check, close it and try a new input. Park further research unless it would change the decision or your ability to reproduce the result.
4. **Save your reasoning from Workshop 05 onward.** In the final code cell, fill `note=""` with your recommendation, evidence and what would change your mind. Return after a week and reconstruct one calculation without the answer.

A successful run can give you a failed pilot. That’s a legitimate result. Running all cells alone cannot finish the independent tasks. Some starter proposals deliberately fail a constraint.

## Your work stays local

The progress tracker starts at Workshop 05 and covers the 16 hands-on workshops. The first project has self-checks only. Call `dashboard()` after setup at any time. Four project reports and the underlying results accumulate in `portfolio/workshops/`. Blank notes preserve your previous reasoning. If the numbers change, update the note to reflect the new evidence. Prior editions’ files stay separate.

For the final investigation, enter your own policy and note in Workshop 18 before opening the unseen period in 19. Implement and check the acceptance rule. Complete the five writing prompts in 20. A rehearsal is labelled separately. A finished submission exports `committee-brief.md` and `committee-watchlist.csv`. A later change to the policy requires fresh evidence.

Use fictional data. The portfolio is excluded from Git and the ZIP, but text entered in a saved notebook stays in that notebook. Back up edited copies before updating. These exercises demonstrate simulated mechanisms and evaluation methods. They do not establish a real model’s accuracy, regulatory compliance, quantum advantage or authority to move money.

## When to use the original lessons

Each notebook has a collapsed **Optional** section at the end with direct links into the six original web courses. Open one when you can name the step you cannot explain. Come back and predict what changing one input would do. The links add no required work.

| When your question is about… | Start in the project | Go deeper only if you need to… |
|---|---|---|
| What a bank can actually pay | 01–04 · Settlement, forecasts, credit and hedging | Compare token claims, pledged assets, capital, bonds or rate sensitivities |
| Why a model worked yesterday | 05–08 · Split a tree, fit a score, test new mornings and diagnose failures | Debug training, compare model families, explain a prediction or investigate deployment drift |
| Why a confident assistant can be wrong | 09–12 · Retrieve, draft, check the action and time the review | Improve multilingual search, inspect attention, evaluate tool calls or test human oversight |
| What a quantum demonstration proves | 13–16 · Diagnose noise, test gates, price a payoff and tune an analog pulse in a hybrid loop | Read matrices, compare device controls or audit a supplier’s performance claim |
| Which idea deserves further investment | 17–20 · Scout a problem, freeze a prototype, replay it and write a recommendation | Trace a source, challenge a benchmark, plan dependencies or expand a brief into a white paper |

**Example of a good stopping point for Workshop 06.** You can explain why a one-group model misses useful patterns, why a tree that memorises tiny groups wastes reviews, and which new mornings you would use to check the repair. You can leave the derivation of the optimiser for a day when you need to change it.

Each workshop also links to one worked example from the [archived collection](https://github.com/CorporalCupcake/learning-center/tree/5f57be153bce187393415c54b26cd654dccac696/textbook/integrated/library). All 20 workshops are self-contained. The [archived coverage report](https://github.com/CorporalCupcake/learning-center/blob/5f57be153bce187393415c54b26cd654dccac696/textbook/integrated/library/reference/README.md) maps the full collection to the three original courses.
