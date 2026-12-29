# The weekend bank

**Can the bank promise a supplier five million dirhams by 10:00 on Saturday?** The account shows three million in cash and two notices for another four million each. Before asking a model for help, work out which money the bank can spend.

Follow one bank from that payment to a funding decision. Each project asks you to predict a result, build something, break one assumption and defend a decision. All records, limits and commercial terms are fictional.

## Choose your next decision

| Project | What you build | Time to allow |
|---|---|---:|
| [1 · Can we pay on time?](01-fund-the-weekend.ipynb) | A cash ladder that survives a duplicate and a delay | 20 min |
| [2 · Which six cases deserve a call?](02-test-the-queue.ipynb) | A trained ranker, a baseline and a test for leakage | 25–30 min |
| [3 · Can an agent assemble the evidence?](03-test-a-read-only-agent.ipynb) | A bounded tool loop that cites a record or hands back the case | 20 min |
| [4 · Can quantum search improve settlement?](04-test-quantum-scheduling.ipynb) | A two-qubit search and an end-to-end benchmark | 30 min |
| [5 · How much liquidity should we reserve?](05-price-the-funding-risk.ipynb) | A forecast backtest, a credit stress and a recommendation | 30 min |

Start with [Project 1](01-fund-the-weekend.ipynb). Budget about two hours across several sittings for a first pass. Pause when you can reproduce a result, explain the failure case and state what would change your decision. No separate reading list is required.

## Pick the depth you need

- **Running an AI project.** Agree on the current process, capacity and stopping rule before a trial. In Projects 1 and 2, name the owner of each input and the action a better prediction would change.
- **Engineering the solution.** Run the code in Projects 2 and 3. Change a timestamp or remove a data source. Explain the consequences for the people outside the model’s chosen queue.
- **Exploring new technology.** Use Projects 3 and 4 to test a capability against a simpler method. Bring the surviving claim to Treasury in Project 5. Specify what evidence would justify spending more.

For a first pass, skip long derivations you can already explain. If a mechanism is unfamiliar, each project links to worked examples at the end. The [extended library](library/00-start.ipynb) includes eight longer builds, all 350 original lessons organised into studies and a searchable topic index. The [coverage report](library/reference/README.md) explains what was checked and what still needs review.

## Your decision brief

Run the dashboard below. Each project ends with `record(…, note="")`. Type a short decision inside the quotes and rerun that cell. The course assembles your results and reasoning into `portfolio/decision-brief.md`. Blank reruns preserve your words. A changed result flags an earlier decision for review.

```python
from pilot import dashboard
dashboard()
```

**Next time you sit down**, reconstruct yesterday’s result from memory before looking at the output. After a week, change the cash delay, review capacity or deadline. Which recommendation survives?

[Open Project 1 →](01-fund-the-weekend.ipynb) · [Setup and file guide](README.md)
