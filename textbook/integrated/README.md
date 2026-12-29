# Building the integrated notebooks

The learner opens the [course guide](../../integrated/README.md). The 20 [workshop manuscripts](core/) build five project folders listed in [workshops.json](../../integrated/resources/workshops.json). Give each a question for its heading, a transfer exercise, a flat Python metrics dictionary and a stopping point. The builder adds navigation, setup and a learner decision cell. The [extended manuscripts](projects/) build the optional projects in [the library](library/README.md). Python fences become executable cells. For the eight longer projects, write each manuscript as Markdown. A line containing only `@@` separates the opening problem and the three project stages. [projects.json](library/resources/projects.json) gives the decisions, dependencies and milestones. The study plan in [route.txt](route.txt) gives the stage, original cases, question, transfer task, worked reasoning and filename slug for each study. Write local links from the relevant root. The builder rewrites links in nested notebooks relative to their final location.

Use Python 3.12. From the repository root, an isolated macOS or Linux build is

```sh
python3.12 -m venv /tmp/weekend-build
source /tmp/weekend-build/bin/activate
python -m pip install -r textbook/integrated/requirements.txt
npm ci --prefix textbook
npm install --prefix /tmp/weekend-dom jsdom
python -B textbook/integrated/studies.py
python -B textbook/integrated/projects.py
node textbook/integrated/check_math.cjs
NODE_PATH=/tmp/weekend-dom/node_modules node textbook/integrated/check_labs.cjs
python -B textbook/integrated/verify.py --execute --refresh-examples --package
python -B textbook/check_courses.py
python -B textbook/check_quantum_examples.py --require-qiskit
```

Commit the source and the portable generated files together. The site entry is [integrated/index.html](../../integrated/index.html). The main ZIP includes exactly 20 workshop notebooks, two synthetic CSVs, a guide and local helpers. The independent reference ZIP contains 77 notebooks, figures, labs, scripts, worked results and review documents. Neither archive includes personal progress, the build system or the website. The builder does not write to the original courses.

## Checks and limitations

[Inventory](inventory.py) follows published order and stable section identifiers. The 65 identifiers now exclusive to Project Management are outside scope. The program rejects duplicate or unassigned lessons. [Study conversion](studies.py) preserves long explanations, code and exercises, gives the notebooks local controls, and applies specific documented edits in the new pathway. Source text corrections fail if the old passage has changed. [Comparison](compare.py) checks the resulting lesson bodies against the source.

[Formatting checks](check_format.py) render Markdown, reject broken paragraph boundaries and ensure the five classifier terms remain together. [Verification](verify.py) uses a temporary directory, separate Jupyter kernels, sequential project handoffs, independent exercises, saved decisions, stale results and the transfer from a learner policy to a new test period. It checks anchors, notebook schemas, figures, input files and both ZIP files. Use `--execute` after any substantive change. Run `--package` after changes to portable files. Packaging verifies that each notebook matches its executed digest. If changes are made to supporting code or data, execute again before packaging.

The reference snapshot is a manually maintained record of retrieval checks. [Replacements](replacements.json) redirects individual sources only inside the new material. When a lesson or an external source changes, recheck the destination, authority, version and applicable dates before updating the snapshot and [review notes](library/reference/README.md). Check explanatory quality separately from mechanical retention and execution.
