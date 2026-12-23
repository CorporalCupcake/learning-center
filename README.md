# Learning Center

[Open the Learning Center](https://corporalcupcake.github.io/learning-center/).

- [AI & Machine Learning](ai-machine-learning/) follows one house listing through 12 short lessons. The same course includes 186 worked cases and interactive exercises, plus 1,242 searchable reference entries.
- [Quantum Computing](quantum-computing/) starts with measurement and builds up to a classifier audit, neutral-atom hardware and financial simulation.
- [Blockchain, Cryptocurrency & Stablecoins](blockchain-crypto-stablecoins/) traces a Saudi-to-UAE supplier payment from ledger entry through settlement.
- [Project Management](project-management/) follows a bank payment tracker through planning, delivery, launch, and handover.
- [Public Health & Epidemiology](public-health-epidemiology/) covers epidemiology, biostatistics, and real-world evidence. Its course outline distinguishes available lectures from planned ones.
- [Banking & Treasury](banking-treasury/) covers the balance sheet, derivatives, funding, liquidity and risk in 19 lessons with four interactive labs. The [banking practice cases](banking-treasury/practice/) combine the three finance courses with downloadable CSV data.

## Writing a lesson

Start with a decision the reader can make. Walk through one example in plain language, then name the idea and show the calculation. Change one detail in the same example and let the reader predict what happens before revealing the answer.

## Build the site

Edit the [AI story lessons](textbook/ai-machine-learning/), [worked cases](textbook/cases.json), and [collection exercises](textbook/collections.json) in the textbook directory. The [reference manuscripts](textbook/chapters/) support the searchable subject index.

```sh
npm ci --prefix textbook
node textbook/build_ai_machine_learning.mjs
python3 public-health-epidemiology/build.py
```

The other courses are edited directly as HTML. GitHub Pages publishes the site from the root of `main`.
