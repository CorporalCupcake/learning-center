# Building the 28 workshops

To take the course, open the [course guide](../../integrated/README.md). To change it, edit the [workshop manuscripts](core/) and the [workshop list](../../integrated/resources/workshops.json). The list groups two or four workshops per project. Each workshop links to selected web lessons and may include an archived example. The keys under `lessons` are HTML paths relative to `courses/`. Use short labels that explain which question each link will help answer.

Start each manuscript with a question as its heading. Include a **Move on when** checkpoint. End the manuscript with **Mental model.** followed by one or two sentences. The builder adds navigation and optional sources.

- Workshops 01–02 belong to a project with `"mode": "reading"`. Show the calculations and decision in Markdown, with optional self-checks. The builder omits the Python kernel, setup and recording cells.
- Workshops 03–28 include an independent exercise and a Python dictionary named `metrics`. Python blocks become executable cells. The builder adds setup and a final cell for recording a decision.

## Rebuild from the repository root

Use Python 3.12 and Node.js. Back up any personal edits to generated notebooks before rebuilding.

```sh
python3.12 -m venv /tmp/weekend-build
source /tmp/weekend-build/bin/activate
python -m pip install -r textbook/integrated/requirements.txt
npm ci --prefix textbook
python -B textbook/integrated/projects.py
node textbook/integrated/check_math.cjs
python -B textbook/integrated/verify.py --package
python -B textbook/check_courses.py
```

The verifier checks rendered formatting, local links and the original lesson paths in every notebook. With `--package` it extracts a temporary ZIP, checks that the two reading cases contain only Markdown, runs each of the 26 hands-on notebooks in a fresh kernel and repeats each with a solution in the disposable copy. It also checks the decision records, final reports and simulated model responses. It saves [weekend-bank.zip](../../integrated/weekend-bank.zip) only after the checks pass. Use `--execute` to run the same tests without replacing the download.

Commit the manuscripts, generated notebooks and verified ZIP together. The ZIP contains 28 notebooks and ten supporting files. Personal progress stays local. Optional examples link to the [archived edition](https://github.com/CorporalCupcake/learning-center/tree/5f57be153bce187393415c54b26cd654dccac696/textbook/integrated) and are independent of the build.
