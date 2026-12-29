# The weekend bank

[Start here](00-start.ipynb) with one question. Can the bank pay a supplier on Saturday if two messages report the same receipt?

**Five projects, about two hours for a first pass.** Use the numbered notebooks in this folder. You can stop after each decision. The times are estimates for someone comfortable with Python and basic statistics. Banking and quantum computing start from first principles.

| Project | What you learn by building it |
|---|---|
| [01 · Fund the weekend](01-fund-the-weekend.ipynb) | Separate bank liabilities, claims and settled cash. Reconcile a duplicate and stress the credit line. |
| [02 · Test the queue](02-test-the-queue.ipynb) | Fit and test an alert ranker under a six-call limit. Catch a late feature and count missed issues. |
| [03 · Test a read-only agent](03-test-a-read-only-agent.ipynb) | Compare a fixed lookup with a tool loop. Verify citations, handle conflicting evidence and test abstention. |
| [04 · Test quantum scheduling](04-test-quantum-scheduling.ipynb) | Simulate two qubits, explain interference and compare a hybrid claim with classical alternatives on deadline and feasibility. |
| [05 · Price the funding risk](05-price-the-funding-risk.ipynb) | Backtest a forecast against two policies, distinguish liquidity from credit risk and defend a decision. |

## Run on your laptop

Open a terminal in `integrated/` in the repository or in `weekend-bank/` after extracting the whole ZIP. Keep the folder together. The five projects read two shared CSV files and need only Python and Jupyter. On macOS or Linux with Python 3.12 installed, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 00-start.ipynb
```

With uv installed, you can use `uv venv --python 3.12`, `uv pip install -r requirements.txt` and `uv run --no-project jupyter lab 00-start.ipynb`. On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell, then the two `python -m` commands above.

Use a fresh kernel for each notebook and run cells in order. Predictions, results and choices use synthetic cases. No model service, GPU, cloud account or quantum device is required. The core runs offline after setup.

## Save the decisions

At the last cell in each project, write one sentence in `note=""` and run the cell. Include what you would do, the number behind it and what would change your mind. The [local helper](pilot.py) writes results and notes into `portfolio/` and assembles `portfolio/decision-brief.md`. Rerun the dashboard in [00-start.ipynb](00-start.ipynb) to see progress. Blank reruns keep prior notes. Changing the numbers flags the old decision for review.

Use fictional data only. The portfolio is excluded from Git and the ZIP. A note you enter directly in a notebook is also part of that notebook if you save it. Keep personal copies separate when syncing devices.

## Look something up

Open the [library index](library/00-start.ipynb) to search 350 lessons and 1,177 indexed topics. The eight [extended projects](library/README.md) and their 68 studies include the full derivations, worked cases, simulations and exercises. Use them to fill a gap or investigate a specific opportunity. Only the extended work needs the larger environment in [library/requirements.txt](library/requirements.txt).

The [coverage report](library/reference/README.md) links each source lesson to its project and documents checks, corrections and outstanding review. The five core projects focus on decisions you can practise quickly. The full subject coverage is in the library.

**Updating from the earlier edition.** The original eight projects, their reference files and supporting studies now live in `library/`. To resume earlier work, copy your original numbered results and milestone notes into `library/portfolio/`. Keep your edited notebooks separately when updating.
