# Optional project library

Use this library when you want a worked example or a deeper investigation. The [twenty main workshops](https://github.com/CorporalCupcake/learning-center/tree/main/integrated) are complete on their own. The eight longer projects below have a separate progress tracker. The service, customers, transactions and model results in the eight projects are fictional.

## Start locally

For the longer projects and specialist simulations, open a terminal inside `library/`. The main course does not need these extra packages. On macOS or Linux with Python 3.12 installed, run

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

Open [00-start.ipynb](00-start.ipynb) with the environment's kernel. Use **Restart Kernel and Run All Cells** to reproduce a notebook. For learning, pause at the prediction questions and run a stage at a time. Keep the folder structure intact. Run the setup cell at the top of the first code example to load the shared tools. JupyterLab may show its source collapsed.

## Find your way around

- **Start** at [00-start.ipynb](00-start.ipynb) for the project list, progress dashboard and lesson search.
- **Projects** are the eight decision notebooks in `projects/`. Each stage links to its supporting studies.
- **Studies** are grouped by project in `studies/`. Their numbers run from 01 to 68. For example, [study 20 on precision, recall and calibration](studies/03-payment-review/20-precision-recall-and-calibration.ipynb#A048) supports Project 3.
- **Resources** include the datasets, diagrams, worked examples and shared Python tools. Open the HTML files in `resources/labs/` directly if your viewer blocks embedded controls.
- **Reference** contains the [coverage report](reference/README.md), lesson and topic maps, source register and test results. Paths in the lookup tables start at the library folder.

## What to work through

| Decision | Work product | Supporting studies |
|---|---|---|
| [1 · Weekend payout](projects/01-weekend-payments.ipynb) | Cash ladder, issuer coverage and stop rule | 01–07 |
| [2 · Borrowing capacity](projects/02-liquidity-forecasting.ipynb) | Scenario loss and forecast replay | 08–17 |
| [3 · Payment review](projects/03-payment-review.ipynb) | Queue policy and quantum measurement audit | 18–30 |
| [4 · Hedge price](projects/04-hedge-pricing.ipynb) | Replication, path pricing and estimation budget | 31–37 |
| [5 · Collateral](projects/05-collateral-allocation.ipynb) | Feasibility certificate and solver comparison | 38–42 |
| [6 · Credit documents](projects/06-credit-document-review.ipynb) | Representation, retrieval and authority checks | 43–55 |
| [7 · Customer calls](projects/07-customer-outreach.ipynb) | Randomised policy evaluation | 56–59 |
| [8 · Committee review](projects/08-investment-committee.ipynb) | Decision paper and replay manifest | 60–68 |

Each project links to its studies at the point of use. The first build is possible from the project alone. For the full learning experience, complete the associated studies, including their changed-case questions and end-of-study transfer problems. A study that is deferred remains on that stage's reading list. [The three spreadsheet cases](studies/08-investment-committee/68-evaluating-technology-investments.ipynb#sheets) offer independent reproductions with the same supplied data.

Study identifiers A, B and Q refer to the original published lesson order. Use [lessons.csv](reference/lessons.csv) for full objectives and exercise prompts, [topics.csv](reference/topics.csv) for section-level lookup and [coverage-audit.csv](reference/coverage-audit.csv) for the source comparison. [The coverage report](reference/README.md) explains corrections, scope and limits. [references.csv](reference/references.csv) distinguishes retrievable sources, bibliographic records, replacements and unresolved checks.

## Your files

- `portfolio/01.json` through `08.json` hold computed decisions. Re-executing a project replaces its result. [The sample committee brief](resources/examples/brief.md) and the adjacent JSON files are worked outputs. A missing earlier result uses the labelled example to allow independent practice.
- Write your own explanation inside a checkpoint's `note` argument. Each nonblank submission overwrites that stage's local text file, such as `portfolio/1.1.txt`. Blank reruns preserve it. Rerun the dashboard for the current status. A project needs three learner explanations and its computed decision. To start again, rename the portfolio folder and clear the notes you entered in saved notebook cells.
- Project 8 writes `portfolio/brief.md` and `portfolio/replay.json`. The first is a worked decision. The second identifies files and package versions seen when preparing the report. For an independent submission, save your own paper separately and attach the outputs, assumptions and failure log.
- Personal work stays local. Use only synthetic inputs. Do not put client details or live bank data in notes. Keep a separate copy of edited notebooks before refreshing the distributed course.
