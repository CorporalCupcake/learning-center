# The weekend bank

An integrated Jupyter course in banking, machine learning and quantum computing. Begin with a supplier waiting for a payment and finish with a committee paper that another analyst can reproduce. The service, customers, transactions and model results in the eight projects are fictional.

## Start locally

Extract the entire course together. In a terminal opened in this directory, use Python 3.12 and a virtual environment. On macOS or Linux with Python 3.12 installed, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 00-start.ipynb
```

With uv installed you can instead run

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
uv run --no-project jupyter lab 00-start.ipynb
```

On Windows use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell, then the two `python -m` commands. The tested software versions are in [requirements.txt](requirements.txt). The build uses CPU-only calculations. The installation downloads packages including PyTorch, so allow several GB of disk space. A 64-bit laptop with 8 GB RAM is a practical starting point. Run one kernel at a time and shut down finished kernels. No account, API key, GPU, cloud service, hardware reservation or private data is needed. Only the linked external readings need a connection after installation.

Open [00-start.ipynb](00-start.ipynb) with the environment's kernel. Use **Restart Kernel and Run All Cells** to reproduce a notebook. For learning, pause at the prediction questions and run a stage at a time. Keep notebooks beside [desk.py](desk.py) and [quantum_lab.py](quantum_lab.py). In a static file viewer, use the links to navigate and JupyterLab to execute. Browser HTML controls can also be opened directly from the extracted labs folder.

## What to work through

| Decision | Work product | Supporting studies |
|---|---|---|
| [1 · Weekend payout](01-cash.ipynb) | Cash ladder, issuer coverage and stop rule | 01–07 |
| [2 · Borrowing capacity](02-funding.ipynb) | Scenario loss and forecast replay | 08–17 |
| [3 · Payment review](03-review.ipynb) | Queue policy and quantum measurement audit | 18–30 |
| [4 · Hedge price](04-pricing.ipynb) | Replication, path pricing and estimation budget | 31–37 |
| [5 · Collateral](05-collateral.ipynb) | Feasibility certificate and solver comparison | 38–42 |
| [6 · Credit documents](06-evidence.ipynb) | Representation, retrieval and authority checks | 43–55 |
| [7 · Customer calls](07-offers.ipynb) | Randomised policy evaluation | 56–59 |
| [8 · Committee review](08-committee.ipynb) | Decision paper and replay manifest | 60–68 |

Each project links to its studies at the point of use. The first build is possible from the project alone. For the full learning experience, complete the associated studies, including their changed-case questions and end-of-study transfer problems. A study that is deferred remains on that stage's reading list. [The three spreadsheet cases](study-68.ipynb#sheets) offer independent reproductions with the same supplied data.

Study identifiers A, B and Q refer to the original published lesson order. Use [lessons.csv](lessons.csv) for full objectives and exercise prompts, [topics.csv](topics.csv) for section-level lookup and [coverage-audit.csv](coverage-audit.csv) for the source comparison. [AUDIT.md](AUDIT.md) explains corrections, scope and limits. [references.csv](references.csv) distinguishes retrievable sources, bibliographic records, replacements and unresolved checks.

## Your files

- `portfolio/01.json` through `08.json` hold computed decisions. Re-executing a project replaces its result. [examples/brief.md](examples/brief.md) and the adjacent JSON files are worked outputs. A missing earlier result uses the labelled example to allow independent practice.
- Write your own explanation inside a checkpoint's `note` argument. Each nonblank submission overwrites that stage's local text file, such as `portfolio/1.1.txt`. Blank reruns preserve it. Rerun the dashboard for the current status. A project needs three learner explanations and its computed decision. To start again, rename the portfolio folder and clear the notes you entered in saved notebook cells.
- Project 8 writes `portfolio/brief.md` and `portfolio/replay.json`. The first is a worked decision. The second identifies files and package versions seen when preparing the report. For an independent submission, save your own paper separately and attach the outputs, assumptions and failure log.
- Personal work stays local. Use only synthetic inputs. Do not put client details or live bank data in notes. Keep a separate copy of edited notebooks before refreshing the distributed course.
