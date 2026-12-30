# The weekend bank

[Start coding in Workshop 03](02-market-data/03-audit-option-data.ipynb) · [Read the banking primer](01-treasury/01-fund-the-weekend.ipynb) · [Download all 28 notebooks](https://github.com/CorporalCupcake/learning-center/raw/main/integrated/weekend-bank.zip)

**Two short readings and 26 coding workshops.** The first two explain the banking decisions with worked examples. You can read them on GitHub or come back when a project needs them. Start with 03 for data science, 09 for an AI assistant, 13 for Qiskit or 25 for blockchain and stablecoins. Work through each project in order.

## How to use a workshop

1. **Predict the result.** Start with the small worked case. Say what you think will happen and why.
2. **Run the example, then make a change yourself.** Repair a function, try a different assumption or design a test. Some starter functions deliberately fail a check. Compare the new outcome with the baseline under the same constraints.
3. **Explain the consequence.** For example, in 06 the detailed tree looks best on past alerts but catches 16 fewer issues on later mornings than a simpler tree. Both spend the same 120 review slots. Can you explain why, repair the model and say which data you would reserve for a fair test?
4. **Use the stopping point.** If you spend 15 minutes on one detail, open the worked check, close it and retry with a different input. Once you can meet **Move on when** and explain the decision, continue. The links to the six web courses are optional.

## Set up Jupyter

Extract the ZIP and open a terminal in `weekend-bank/`, or start in `integrated/` in the Git checkout. Keep the nine folders and `resources/` together. On macOS or Linux with Python 3.12, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 02-market-data/03-audit-option-data.ipynb
```

On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell before the two `python -m` commands. With uv, run `uv venv --python 3.12`, `uv pip install -r requirements.txt` and `uv run --no-project jupyter lab`.

**Updating an older copy?** Back up edited notebooks and `portfolio/` first. Several folders moved. Start this edition in a fresh folder if you have saved results from a previous edition. Reinstall the requirements and restart the kernel. Run the setup cell at the start of each coding notebook, even when collapsed.

## What you build

| Workshops in order | What you should be able to demonstrate |
|---|---|
| [01 · Settlement and liquidity](01-treasury/01-fund-the-weekend.ipynb) · [02 · Credit and rates](01-treasury/02-credit-and-rate-risk.ipynb) | Trace one payment through the balance sheet. Explain why a solvent bank might need cash, how a loan earns money and when a hedge creates a funding need. |
| [03 · Audit quotes](02-market-data/03-audit-option-data.ipynb) · [04 · Recover prices](02-market-data/04-recover-missing-quotes.ipynb) | Audit a historical TSLA feed in pandas. Withhold five contracts, fit scikit-learn pipelines and show how a high R² can coexist with five unusable estimates. |
| [05 · Queue design](03-payment-ai/05-build-the-review-queue.ipynb) · [06 · Trees and overfitting](03-payment-ai/06-train-a-risk-model.ipynb) · [07 · Paired trial](03-payment-ai/07-test-the-intervention.ipynb) · [08 · Drift and rollback](03-payment-ai/08-run-a-shadow-trial.ipynb) | Choose six alerts for review each morning. Compare logistic regression, trees and a random forest, diagnose underfitting and overfitting, then check whether intervening actually helps. |
| [09 · Policy retrieval](04-evidence-agent/09-retrieve-the-right-clause.ipynb) · [10 · Structured answers](04-evidence-agent/10-check-the-draft.ipynb) · [11 · Tool control](04-evidence-agent/11-bound-the-agent.ipynb) · [12 · Release decision](04-evidence-agent/12-decide-on-assistance.ipynb) | Retrieve a policy that was available to this user on this date. Validate generated answers, route tool calls, time human review and decide whether to release the assistant. |
| [13 · States, gates and noise](05-quantum/13-read-a-quantum-state.ipynb) · [14 · CNOT, SWAP and search](05-quantum/14-search-feasible-schedules.ipynb) · [15 · Payoff sampling](05-quantum/15-estimate-a-payoff.ipynb) · [16 · Hybrid benchmark](05-quantum/16-audit-a-quantum-claim.ipynb) | Use Qiskit and Aer to distinguish states, diagnose measurement errors, fix a circuit, price a payoff and test a supplier’s hybrid workflow against a classical baseline. |
| [17 · Select a problem](06-research-pilot/17-select-an-opportunity.ipynb) · [18 · Build a challenger](06-research-pilot/18-build-a-challenger.ipynb) · [19 · Stress the fallback](06-research-pilot/19-replay-the-stress.ipynb) · [20 · Defend the roadmap](06-research-pilot/20-defend-the-roadmap.ipynb) | Select a technology opportunity, test a funding policy on unseen days and produce a committee brief with costs, failure conditions and a 90-day plan. |
| [21 · Cite a result](07-research-copilot/21-build-the-research-copilot.ipynb) · [22 · Handle a challenge](07-research-copilot/22-demo-the-research-agent.ipynb) | Build a research copilot over your results. Require it to cite the correct value and unit, reject an unauthorised request and say when the evidence is insufficient. |
| [23 · Implied volatility](08-option-pricing/23-implied-volatility.ipynb) · [24 · Qiskit benchmark](08-option-pricing/24-quantum-pricing-benchmark.ipynb) | Return to the same TSLA quotes. Infer volatility from one strike, test another and compare a simulated pricing circuit with a classical calculation under identical assumptions. |
| [25 · Blockchain receipts](09-blockchain-stablecoins/25-trace-a-token-transfer.ipynb) · [26 · Stablecoin reserves](09-blockchain-stablecoins/26-stress-the-stablecoin.ipynb) · [27 · Market depth and FX](09-blockchain-stablecoins/27-price-the-weekend-exit.ipynb) · [28 · Payout incident](09-blockchain-stablecoins/28-decide-the-payment-pilot.ipynb) | Follow a Saudi-to-UAE payment, stress redemption and liquidity, reconcile duplicate messages and make the case for or against a pilot. |

**Optional blockchain project.** You can start 25–28 independently or leave them until after the main course. The four workshops use the same fictional Harbor case as the web course and link to all 41 lessons by topic. Use the standard setup above. No wallet, account or real funds are involved.

**For a CTO demo**, try 09–12 followed by 21–22 for an assistant, or 03–04, 13–16 and 23–24 for pricing. Begin with the simplest alternative. Show the result, one failure you caught and what evidence would justify a pilot. Use 17–20 when you want to turn that reasoning into an investment recommendation.

## Which measurement should I trust?

| Question | Workshop | First check |
|---|---|---|
| Should I remove similar features? | 03 and 06 | Compare Pearson and Spearman correlation, correlation distance and Euclidean distance. Remove a redundant feature and see whether the prediction or just the explanation changes. |
| What does a high R² buy me? | 04 and 18 | Compare errors in dollars, the bid–ask range or a funding shortfall with the score. |
| Can I use the score as a probability? | 05–06 | Check base rates, precision and recall at the available capacity. Compare predicted probabilities with observed frequencies. |
| Did the intervention cause an improvement? | 07–08 | Check the trial design, uncertainty, cost, subgroup outcomes and what changed after training. |
| Can I rely on a generated recommendation? | 10–12 and 21–22 | Test the source, date, scope, value, unit and fallback. Count unsupported answers separately from referrals. |
| Is a quantum result useful? | 13–16 and 23–24 | Separate model assumptions, numerical approximation, sampling and noise. Include state preparation, compilation and failures in the comparison. |

## Local models, data and limits

The default path works offline after installing the requirements. Workshops 10, 21 and 22 include reproducible examples with simulated responses. They test your software. They cannot measure how well a live model performs.

For real local generation, install and open [Ollama](https://ollama.com/download). In a terminal run `ollama pull gemma3:1b` for 10 or `ollama pull qwen3:1.7b` for 21–22. After the checks in the notebook, set `run_local = True`. The Python client is included. The Ollama app and model files are separate downloads. Use only the training examples. Qiskit simulations run on your machine and require no hardware account.

[The options data](resources/data/tsla-calls.csv) contains 21 TSLA calls from the [Cboe DataShop Option EOD Summary sample](https://datashop.cboe.com/option-eod-summary). The rows use the 15:45 US Eastern bid and ask on 25 August 2023, expiry 15 September, strikes USD 190 to 290 in steps of 5. Spot is the stock bid–ask midpoint, (238.32 + 238.34) ÷ 2 = 238.33. This is a single historical snapshot. Recovering missing prices on that date says nothing about forecasting future prices. The bank, payment logs, policies and supplier cases are fictional.

## Keep your work

In the last code cell, write a recommendation, the evidence and what would change your mind in `note=""`. Run `dashboard()` after setup to see progress. The 26 coding workshops write results and eight project reports to `portfolio/workshops/`. Blank notes preserve earlier decisions. If results change, revise your explanation. A pilot that fails a fair test is a valid result.

In 18, commit to a policy and record your reasoning before opening the unseen period in 19. Test the decision rule and the stale-file fallback. In 20, complete the five writing prompts. The rehearsal stays separate from `committee-brief.md` and `committee-watchlist.csv`. The research assistant in 21–22 can use selected numbers from your saved results. It also has labelled examples for practice without prior work.

The portfolio stays out of Git and the download. Anything typed into a notebook stays in that file when you save it. Keep private data out of the exercises.
