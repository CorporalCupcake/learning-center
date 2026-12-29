# Learning Center

[Open the Learning Center](https://corporalcupcake.github.io/).

[The weekend bank](integrated/) brings Banking &amp; Treasury, AI &amp; Machine Learning and Quantum Computing together in five practical Jupyter projects. Eight longer projects and 68 studies are available in the [optional library](integrated/library/README.md). [Download the course](integrated/weekend-bank.zip) or open [the first notebook](integrated/00-start.ipynb). The [course guide](integrated/README.md) covers setup and progress. The [build guide](textbook/integrated/README.md) explains how to regenerate the material and check coverage.

- [AI & Machine Learning](ai-machine-learning/) has 203 lessons in one sequence. Unit 1 teaches data science and statistics by hand. Unit 3 introduces Python and SQL. Unit 8 follows one time series from a handwritten forecast to a walk-forward evaluation and a staffing decision.
- [Quantum Computing](quantum-computing/) has 85 lessons and 21 labs. It builds from measurements and probabilities to qubits, circuits, quantum algorithms, hardware, quantum AI and banking applications. Lesson 13 introduces Qiskit. The [offline simulator](quantum-computing/quantum_lab.py) uses the Python standard library. The [Deutsch circuit](quantum-computing/deutsch.py) runs all four one-bit functions in Qiskit.
- [Blockchain, Cryptocurrency & Stablecoins](blockchain-crypto-stablecoins/) follows a payment through bank records, Bitcoin, Ethereum, markets, token issuance and redemption in 41 lessons with nine labs.
- [Project Management](project-management/) takes a bank payment tracker from a funding request through planning, delivery, launch and handover in 36 lessons with three labs.
- [Public Health & Epidemiology](public-health-epidemiology/) has 113 lectures and one diagnostic across nine blocks. Study population health, applied biostatistics, evidence and research design.
- [Banking & Treasury](banking-treasury/) covers a bank’s accounts, lending, valuation, derivatives and liquidity in 62 lessons with four labs. The [final spreadsheet exercises](banking-treasury/practice/) draw on banking, stablecoins and quantum computing.
- [Research & White Papers](research/) follows an emerging technology claim through evidence review, study design, analysis, writing, publication and updates in 40 lessons with seven labs. The [practice kit](research/research-kit.zip) includes synthetic data, reproducible Python analysis and working templates.
- [Presentations](presentations/) turns the synthetic payment study into a committee briefing in 32 lessons with eight labs, a timed rehearsal and an [editable slide deck](presentations/kit/briefing.pptx).

## Writing a lesson

Use the [15 tutoring principles and 42 detailed checks](TEACHING-GUIDE.md) for every course. Start with what the reader already knows. Explain the idea, name it when the distinction matters and then introduce the formal details. Work through numbers before variables, explain the meaning of the symbols and identify which assumptions the conclusion needs.

Edit each lesson ending in the [tutoring manuscripts](textbook/tutoring/). Use the path in the course outline as the key. Give the reader a new question about the same example, a reasoned answer that repairs a plausible mistake, and one or two sentences they can use to derive the conclusion again. The optional draft stays on the page for self-comparison. It is separate from saved course notes.

For hand-written lessons that load `assets/courses.js`, put inline LaTeX inside `\( … \)` and displayed equations inside `\[ … \]`. Explain each quantity before relying on a formula. Keep each expression in one HTML text node, escape `&` as `&amp;` and `<` as `&lt;`. The local KaTeX renderer leaves code and currency amounts alone.

## Building and checking the site

```sh
npm ci --prefix textbook
node textbook/build_ai_machine_learning.mjs
python3 public-health-epidemiology/build.py
python3 textbook/research/build.py
python3 textbook/research/check.py
python3 -B textbook/presentations/build.py
python3 -B textbook/presentations/check.py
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

GitHub Pages publishes the root of `main`. Commit both the source material and its generated pages. Edit the courses using `assets/reading-course.css` as HTML outside the generated regions described below.

## Maintaining Presentations

Edit the [lesson manuscript](textbook/presentations/lessons.txt), [references](textbook/presentations/sources.txt) and [slide content](textbook/presentations/slides.json). Keep lesson filenames stable for saved practice notes. The regular build uses Python’s standard library and packs the checked-in deck, PDF, cues and worksheets into the practice kit.

When changing the slide content or layout, first run [deck.py](textbook/presentations/deck.py) with python-pptx 1.0.2 and reportlab 4.2.5 in an isolated Python environment. Rebuild and check as above. Verify the slide numbers, [storyboard timings](presentations/kit/storyboard.csv), [timed routes](presentations/studio.js) and figures against the Research example.

## Maintaining Research & White Papers

Edit [the manuscript](textbook/research/lessons.txt), [checks](textbook/research/checks.txt), [sources](textbook/research/sources.txt) and [worked paper](textbook/research/model.html). The research build writes the HTML, notebook prompts and ZIP. Keep existing lesson slugs stable because they identify saved notes. The course stores only practice entries the learner explicitly saves in the browser.

Edit the [practice files](research/kit/) directly. If the synthetic inputs change, rerun `python3 research/kit/analyse.py` before rebuilding. Verify the worked paper, affected lessons, [lab calculations](research/desk.js) and expected results together. The research check runs trusted example code and extracts the ZIP to a temporary directory to reproduce the table and test invalid inputs.

## Maintaining the prediction exercises

The AI build also runs [the exercise builder](textbook/build_decisions.mjs). Edit the [cases and unit challenges](textbook/decisions/) for AI, Banking, Project Management and Blockchain there. The builder reads the course outlines, matches each case by filename and replaces the marked `decision:` regions. Each unit opens with three steps and ends with a problem you can solve before opening its answer.

All 342 prediction exercises in these four courses can be answered directly from the question. Ask for a prediction and a reason, then show how to reach the answer. The [shared answer checker](assets/trace.js) compares them locally and never runs learner input. The Quantum course uses the same checker for its circuit and algorithm exercises.

## Maintaining the AI course

The [reading order](textbook/course-plan.mjs) places the [12 unit openings](textbook/ai-machine-learning/), 133 conversational lessons, 32 detailed chapters and [26 workshops](textbook/workshops/) in the same sequence. Search and the [downloadable topic map](ai-machine-learning/topic-index.csv) point into this sequence. The former case URLs only forward existing bookmarks.

- Edit the [opening examples](textbook/cases.json), [follow-up questions and worked answers](textbook/dialogues.json) and [group exercises](textbook/collections.json) in the textbook directory. The filenames in [the catalogue](assets/catalog.js) identify lessons and saved progress. The [stable lesson IDs](textbook/lesson-ids.json) fix the original order for all 186 examples.
- Edit the diagrams, text and interactive scripts in [the lesson HTML](ai-machine-learning/practice/) outside the marked `course:` regions. The build replaces those regions with the opening example, exercise and course navigation. Keep the worked method visible in the main reading. Reserve closed answer panels for questions the reader can already attempt.
- The [chapter manuscripts](textbook/chapters/) supply the full explanations. [Chapter openings](textbook/chapter-openings.json) add the opening question, example, explanation, exercise and solution. [Chapter conversations](textbook/chapter-dialogues.json) develop the same example and vary one assumption. [Section examples](textbook/section-examples.json) use the numbered headings as keys. Give every numbered section a short explanation or worked calculation before the technical heading. The [source map](textbook/ai-machine-learning/topic-index.csv) uses the original line numbers as permanent bookmark IDs. Keep those numbers fixed when adding paragraphs. If a heading changes, update the matching section titles in the map.
- [Transfers](textbook/transfers.json) place 53 examples and five chapters in Banking and Project Management. The builder updates the marked example, solution and chapter regions on those pages, and leaves forwarding pages for old bookmarks. The AI search covers 1,093 topics. The other 149 have destinations in those two courses.
- The coverage check follows the reading order, checks all original examples appear inside their lessons, resolves all 1,242 topic destinations and tests local links. It verifies structure. A subject review must still check the reasoning and the examples.

The AI curriculum review drew on [Stanford CS229](https://cs229.stanford.edu/), [Google’s Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) and [Full Stack Deep Learning](https://fullstackdeeplearning.com/course/2022/) for foundations, training, testing, data quality and deployment. The forecasting lessons also draw on [Forecasting: Principles and Practice](https://otexts.com/fpp3/).
