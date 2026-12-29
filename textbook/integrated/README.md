# Building the 20 workshops

To take the course, open the [course guide](../../integrated/README.md). To change it, edit the [workshop manuscripts](core/) and the [workshop list](../../integrated/resources/workshops.json). The list groups four workshops into each of five projects and pairs each workshop with selected original web lessons and one optional archived example. The keys under `lessons` are HTML paths relative to `courses/`. Use short labels that explain which question each link will help answer.

Start each manuscript with a question as its heading. Include an independent exercise, a Python dictionary named `metrics` and a **Move on when** checkpoint. End the manuscript with **Mental model.** followed by one or two sentences. Python code blocks become executable cells. The builder adds navigation, setup and a final cell for recording a decision.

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

The verifier checks rendered formatting, local links and the original lesson paths in every notebook. With `--package` it extracts a temporary ZIP, runs every notebook in a fresh kernel and tests the decision records and final reports. It saves [weekend-bank.zip](../../integrated/weekend-bank.zip) only after the checks pass. Use `--execute` to run the same tests without replacing the download.

Commit the manuscripts, generated notebooks and verified ZIP together. The ZIP contains 20 notebooks and eight supporting files. Personal progress stays local. Optional examples link to the [archived edition](https://github.com/CorporalCupcake/learning-center/tree/5f57be153bce187393415c54b26cd654dccac696/textbook/integrated) and are independent of the build.
