# Learning Center

[Open the Learning Center](https://corporalcupcake.github.io/learning-center/).

- [AI & Machine Learning](ai-machine-learning/) has 250 lessons in one sequence. Follow a listing from a simple decision rule through model training, then test an assistant, audit a bank’s review queue and defend a release decision.
- [Quantum Computing](quantum-computing/) starts with a detector click and builds toward circuit design, hardware, quantum machine learning and financial simulation in 71 lessons with 14 labs.
- [Blockchain, Cryptocurrency & Stablecoins](blockchain-crypto-stablecoins/) follows a payment through bank records, Bitcoin, Ethereum, markets, token issuance and redemption in 41 lessons with nine labs.
- [Project Management](project-management/) takes a bank payment tracker from a funding request through planning, delivery, launch and handover in 24 lessons with three labs.
- [Public Health & Epidemiology](public-health-epidemiology/) has 113 lectures and one diagnostic across nine blocks. Study population health, applied biostatistics, evidence and research design.
- [Banking & Treasury](banking-treasury/) covers a bank’s accounts, lending, valuation, derivatives and liquidity in 39 lessons with four labs. The [final spreadsheet exercises](banking-treasury/practice/) draw on banking, stablecoins and quantum computing.

## Writing a lesson

Start with a decision the reader can make. Walk through one example in plain language, then name the idea and show the calculation. Change one detail in the same example and let the reader predict what happens before revealing the answer. Cut repetition while keeping the explanation, assumptions and limits.

## Building and checking the site

```sh
npm ci --prefix textbook
node textbook/build_ai_machine_learning.mjs
python3 public-health-epidemiology/build.py
python3 textbook/check_courses.py
```

GitHub Pages publishes the root of `main`. Commit both the source material and its generated pages. The four courses that use `assets/reading-course.css` are edited directly as HTML.

## Maintaining the AI course

The [reading order](textbook/course-plan.mjs) places the [12 unit openings](textbook/ai-machine-learning/), 186 interactive lessons, 37 detailed chapters and [15 workshops](textbook/workshops/) in the same sequence. Search and the [downloadable topic map](ai-machine-learning/topic-index.csv) point into this sequence. The former case URLs only forward existing bookmarks.

- Edit the [opening examples](textbook/cases.json) and [group exercises](textbook/collections.json) in the textbook directory. The filenames in [the catalogue](assets/catalog.js) identify lessons and saved progress. Keep their original order stable when editing the reading order.
- Edit the diagrams, text and interactive scripts in [the lesson HTML](ai-machine-learning/practice/) outside the marked `course:` regions. The build replaces those regions with the opening example, exercise and course navigation.
- The [chapter manuscripts](textbook/chapters/) supply the full explanations. [Chapter openings](textbook/chapter-openings.json) add the opening question, example, explanation, exercise and solution. [Section examples](textbook/section-examples.json) use the numbered headings as keys. If manuscript headings move, update the [source map](textbook/ai-machine-learning/topic-index.csv) before building.
- The coverage check follows the reading order, checks all original examples appear inside their lessons, resolves all 1,242 topic destinations and tests local links. It verifies structure. A subject review must still check the reasoning and the examples.

The AI curriculum review drew on [Stanford CS229](https://cs229.stanford.edu/), [Google’s Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) and [Full Stack Deep Learning](https://fullstackdeeplearning.com/course/2022/) for foundations, training, testing, data quality and deployment.
