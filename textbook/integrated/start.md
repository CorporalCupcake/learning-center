# Optional project library

[Main workshops](https://github.com/CorporalCupcake/learning-center/tree/main/integrated) · [Library setup](README.md)

These projects are independent extensions. Use the search below to find a specific topic or choose a project for a longer investigation.

At 10:00 a supplier needs five million dirhams. The bank has three million in cash, a facility for four million and a new message claiming four million more. A second copy of that message arrived a minute later. **How much can the bank actually spend?** Start with [the payment log](resources/data/settlement.csv). Circle each unique obligation and put a tick beside every amount the bank can use today.

That is the first job at a fictional bank. Eight projects take you from the operations desk to an investment committee. You will reconcile accounts, forecast liquidity, estimate risk, build and test models, follow quantum states by hand, simulate controls, challenge a commercial claim and defend an investment decision. All account data, training examples and project decisions are educational. Real pilot reports in the studies are identified separately.

**First sitting** · Open [the cash desk](projects/01-weekend-payments.ipynb), read the problem and run stage 1.1. You can produce a checked event register before studying calculus or qubits. Return here to see your progress.

@@

## Your portfolio

Run the setup cell and dashboard below to read your local `portfolio/`. Each project has three milestones. Write a sentence explaining your evidence in the `note` argument of a checkpoint, then run it. A blank note leaves prior work alone. A project counts when all three notes and the exported result exist.

```python
from desk import dashboard
dashboard()
```

@@

## Decide how much support you need

Read the decision before opening a study. Predict an outcome or draw the smallest example. Work through the explanation and the code, test one failure and save a claim with a limitation. The studies hold the detailed foundations, counterexamples, diagrams and worked exercises. Work through the studies attached to each stage to complete the full course. You may finish a first build before returning for that depth.

**Use what you already know.** A false alarm rate of 1% sounds small. Of 10,000 cases, 100 truly need intervention and the model finds 80. How many calls help? If your calculation feels automatic, spend the time on the intervention and capacity questions instead.

<details><summary>Check the denominator</summary>Among 9,900 other cases expect 99 false alarms. Of 179 alerts, 80 are true, roughly 45%. Whether contact helps those 80 requires a different comparison. Revisit <a href="studies/01-weekend-payments/07-sampling-bias-and-base-rates.ipynb">sampling and base rates</a> and use Project 7 for effects.</details>

**Build the unfamiliar pieces from the beginning.** The bank lends 5 by crediting an account. What changes on its two sides? A qubit yields zero about half the time. What does that observation leave unresolved?

<details><summary>Check the mechanisms</summary>Loans and deposits both rise by 5. Cash moves later if settlement requires it. See <a href="studies/01-weekend-payments/01-cash-ladder-reconciliation.ipynb#B001">the bank’s balance sheet</a>. The counts estimate one measurement distribution. Two states with different relative phases can fit those counts and disagree under a different measurement. Start <a href="studies/03-payment-review/23-quantum-states-and-measurement.ipynb#Q001">with one preparation</a> at Project 3.</details>

**Use retrieval to decide when to move on.** Rebuild one intermediate result unaided, name the choice that could change it and show a test that would catch your mistake. If one step is unclear, return to that particular example. You can defer an extension without deferring the whole project.

| When to return | Retrieve without looking | Then change one assumption |
|---|---|---|
| Next day | Trace a repeated cash notification | Change the amount on the second notice |
| At the next project | Explain one old output to the new decision owner | Remove a source of information available only after the decision |
| A week later | Derive one result from the saved note | Switch a constraint, unit or measurement basis |
| At committee review | Reproduce a number from each project | Identify the strongest competing explanation and the test it needs |

## Finding the deeper material

Open a project in `projects/` and follow its links to the matching folder in `studies/`. Study numbers run from 01 to 68 across all eight projects. For example, [study 20](studies/03-payment-review/20-precision-recall-and-calibration.ipynb#A048) covers precision, recall and calibration in Project 3.

The numbering in case studies refers to their source within this course. **A** identifies AI and machine learning, **B** banking and **Q** quantum. For example, a reference to quantum lesson 21 means Q021. Use the notebook's table of contents to find that heading. If a notebook viewer opens a link at the top, search for its case identifier or the section title. Run a notebook from its first cell in a fresh kernel. Separate studies use their own examples and unit conventions. A housing example isolates a statistical point. Never pool its prices with bank balances.

- [Lesson map](reference/lessons.csv) connects each original question, core reasoning, learning goals, method headings, transfer check and project application to a study.
- [Concept index](reference/topics.csv) links objectives to individual detailed sections. [Unit purposes](reference/units.csv) records the original progression.
- [Audit and corrections](reference/README.md) explains the checks. [Reference register](reference/references.csv) records access limits. [Installation and file guide](README.md) explains the local environment.

The next cell searches those local tables. Change the query to `settlement`, `attention`, `Q021` or a term from a project. It matches the concept and section first and then broader lesson descriptions. The result includes a location inside the course. An empty match can mean you need a different spelling.

```python
import csv
from desk import ROOT
from IPython.display import Markdown, display

def find_study(query, limit=12):
    found = {}
    for name in ("topics.csv", "lessons.csv"):
        with (ROOT / "reference" / name).open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                description = row.get("section") or row.get("question")
                if query.casefold() in " ".join(row.values()).casefold():
                    found[row["study"]] = f'{row["lesson"]} · {description}'
    links = [f"- [{label}]({path})" for path, label in list(found.items())[:limit]]
    display(Markdown(f"**{len(found)} locations**\n\n" + "\n".join(links)))

find_study("settlement")
```

**Working files.** `resources/desk.py` reads the three CSVs and writes JSON results and your notes under `portfolio/`. Project 8 also writes a brief and replay manifest. The [example brief](resources/examples/brief.md) previews the finished product. Missing earlier results are explicitly labelled when a project falls back to an example. Copy personal notes and modified notebooks before replacing a course directory.

**Experiments.** The local interactive figures use HTML controls. Predict what will change, move one control, then explain the direction and magnitude. If a reader blocks embedded content, open the named HTML file from the extracted `resources/labs/` folder in a browser. All numerical experiments run locally on CPU. Qiskit is used only for ideal simulation. Device descriptions and jurisdictional cases are snapshots and require independent checking before professional use.

[Begin with the cash ladder →](projects/01-weekend-payments.ipynb)
