# Learning Library

Open the [Learning Library](https://corporalcupcake.github.io/gulf-bank-ai-curriculum/) to switch between the four courses.

## Choose a starting point

- [Original catalog](https://corporalcupcake.github.io/gulf-bank-ai-curriculum/catalog.html) — browse 186 interactive lessons by topic and track progress.
- [AI from One House Listing](https://corporalcupcake.github.io/gulf-bank-ai-curriculum/conversational/) — follow Oak Street through 12 lessons or explore 186 cases in 29 collections.
- [Quantum Computing & Quantum AI](https://corporalcupcake.github.io/gulf-bank-ai-curriculum/quantum/) — 48 lessons and eight labs.
- [Public Health & Epidemiology](https://corporalcupcake.github.io/public-health/) — nine study blocks.
- [Find a topic](https://corporalcupcake.github.io/gulf-bank-ai-curriculum/conversational/topics.html) — search the cases and 1,242 textbook entries.
- [Short study plan](https://corporalcupcake.github.io/gulf-bank-ai-curriculum/study-plan.html) — follow the shorter route through the interactive lessons.

## Maintain the site

The full curriculum uses [the lesson catalog](assets/catalog.js) for study order and progress. Each interactive lesson lives in [lessons](lessons/). Shared styles and interactions live in [assets](assets/).

Edit the [story chapters](textbook/conversational/), [cases](textbook/cases.json) and [collection exercises](textbook/collections.json) in the textbook directory. The topic index matches section headings and line numbers in the [source chapters](textbook/chapters/).

Rebuild the conversational reader from the repository root with Node.js 22 or later.

```sh
npm ci --prefix textbook
node textbook/build_conversational.mjs
```

Commit the generated pages in [conversational](conversational/) alongside the sources. GitHub Pages publishes from the root of the main branch.
