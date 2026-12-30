# Maintaining the Learning Center

Run the commands below from the repository root.

[Archived worked examples](https://github.com/CorporalCupcake/learning-center/tree/5f57be153bce187393415c54b26cd654dccac696/textbook/integrated/library)

## Writing a lesson

Use the [15 tutoring principles and 42 detailed checks](TEACHING-GUIDE.md) for every course. Start with what the reader already knows. Explain the idea, name it when the distinction matters and then introduce the formal details. Work through numbers before variables, explain the meaning of the symbols and identify which assumptions the conclusion needs.

Edit each lesson ending in the [tutoring manuscripts](tutoring/). Use the path in the course outline as the key. Give the reader a new question about the same example, a reasoned answer that repairs a plausible mistake, and one or two sentences they can use to derive the conclusion again. The optional draft stays on the page for self-comparison. It is separate from saved course notes.

For hand-written lessons that load `courses/assets/courses.js`, put inline LaTeX inside `\( … \)` and displayed equations inside `\[ … \]`. Explain each quantity before relying on a formula. Keep each expression in one HTML text node, escape `&` as `&amp;` and `<` as `&lt;`. The local KaTeX renderer leaves code and currency amounts alone.

## Building and checking the site

```sh
npm ci --prefix textbook
node textbook/build_ai_machine_learning.mjs
python3 textbook/research/build.py
python3 textbook/research/check.py
python3 -B textbook/build_tutoring.py
python3 textbook/check_courses.py
python3 textbook/check_decisions.py
node textbook/check_quantum_modes.mjs
node textbook/check_quantum_math.mjs
python3 textbook/check_quantum_examples.py
```

For the complete quantum check, install Qiskit in a virtual environment and run the checker there. Without it, the standard-library tests still run and the checker reports which SDK exercises it skipped.

```sh
python3 -m venv /tmp/learning-quantum
/tmp/learning-quantum/bin/python -m pip install "qiskit>=2.2,<3"
/tmp/learning-quantum/bin/python textbook/check_quantum_examples.py --require-qiskit
```

GitHub Pages publishes the root of `main`. Commit both the source material and its generated pages. Edit the courses using `courses/assets/reading-course.css` as HTML outside the generated regions described below.

## Maintaining Research & White Papers

Edit [the manuscript](research/lessons.txt), [checks](research/checks.txt), [sources](research/sources.txt) and [worked paper](research/model.html). The research build writes the HTML, notebook prompts and ZIP. Keep existing lesson slugs stable because they identify saved notes. The course stores only practice entries the learner explicitly saves in the browser.

Edit the [practice files](../courses/research/kit/) directly. If the synthetic inputs change, rerun `python3 courses/research/kit/analyse.py` before rebuilding. Verify the worked paper, affected lessons, [lab calculations](../courses/research/desk.js) and expected results together. The research check runs trusted example code and extracts the ZIP to a temporary directory to reproduce the table and test invalid inputs.

## Maintaining the prediction exercises

The AI build also runs [the exercise builder](build_decisions.mjs). Edit the [cases and unit challenges](decisions/) for AI, Banking, Project Management and Blockchain there. The builder reads the course outlines, matches each case by filename and replaces the marked `decision:` regions. Each unit opens with three steps and ends with a problem you can solve before opening its answer.

All 318 prediction exercises in these four courses can be answered directly from the question. Ask for a prediction and a reason, then show how to reach the answer. The [shared answer checker](../courses/assets/trace.js) compares them locally and never runs learner input. The Quantum course uses the same checker for its circuit and algorithm exercises.

## Maintaining the AI course

The [reading order](ai-machine-learning/course-plan.mjs) places the [12 unit openings](ai-machine-learning/), 133 conversational lessons, 32 detailed chapters and [26 workshops](workshops/) in the same sequence. Search and the [downloadable topic map](../courses/ai-machine-learning/topic-index.csv) point into this sequence. The AI builder updates the bookmark map in [404.html](../404.html). GitHub Pages uses it to send old course and case URLs to the right lesson.

- Edit the [opening examples](ai-machine-learning/cases.json), [follow-up questions and worked answers](ai-machine-learning/dialogues.json) and [group exercises](ai-machine-learning/collections.json) in the AI manuscripts folder. The filenames in [the catalogue](../courses/assets/catalog.js) identify lessons and saved progress. The [stable lesson IDs](ai-machine-learning/lesson-ids.json) fix the original order for all 186 examples.
- Edit the diagrams, text and interactive scripts in [the lesson HTML](../courses/ai-machine-learning/practice/) outside the marked `course:` regions. The build replaces those regions with the opening example, exercise and course navigation. Keep the worked method visible in the main reading. Reserve closed answer panels for questions the reader can already attempt.
- The [chapter manuscripts](chapters/) supply the full explanations. [Chapter openings](ai-machine-learning/chapter-openings.json) add the opening question, example, explanation, exercise and solution. [Chapter conversations](ai-machine-learning/chapter-dialogues.json) develop the same example and vary one assumption. [Section examples](ai-machine-learning/section-examples.json) use the numbered headings as keys. Give every numbered section a short explanation or worked calculation before the technical heading. The [source map](ai-machine-learning/topic-index.csv) uses the original line numbers as permanent bookmark IDs. Keep those numbers fixed when adding paragraphs. If a heading changes, update the matching section titles in the map.
- [Transfers](ai-machine-learning/transfers.json) place 53 examples and four chapters in Banking and Project Management. The builder updates the marked example, solution and chapter regions on those pages. The AI search covers 1,093 topics. The other 132 have destinations in those two courses.
- The coverage check follows the reading order, checks all original examples appear inside their lessons, resolves all 1,225 topic destinations and tests local links. It verifies structure. A subject review must still check the reasoning and the examples.

The AI curriculum review drew on [Stanford CS229](https://cs229.stanford.edu/), [Google’s Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) and [Full Stack Deep Learning](https://fullstackdeeplearning.com/course/2022/) for foundations, training, testing, data quality and deployment. The forecasting lessons also draw on [Forecasting: Principles and Practice](https://otexts.com/fpp3/).
