# Public Health & Epidemiology

A self-study curriculum (about 119 weeks, 9 blocks) for a career in AI-enabled public health and epidemiology. The lectures are plain HTML and CSS, so they work in any browser, on a phone, and offline.

## Structure

```
Curriculum.md            the master plan (blocks, lectures, projects, rules)
index.html               study hub, generated from Curriculum.md by build.py
build.py                 rebuilds index.html (Python 3, standard library only)
lectures/
  _template.html         starting point for every lecture
  block-1/1-01-*.html    one file per lecture, named N-MM-slug.html
assets/
  css/style.css          shared styles (mobile, dark mode, print)
  js/math.js             maths rendering setup
  js/progress.js         mark-as-done (saved in the browser)
  js/viz.js              tiny chart/diagram kit for interactive widgets (no dependencies)
  js/widgets/N-MM.js     one file of interactive widgets per lecture
  vendor/katex/          KaTeX 0.16.22 (MIT), bundled so maths renders offline
```

## Studying

Open `index.html` in a browser. Each lecture has collapsible exercise answers, and **Print → Save as PDF** gives a clean copy with all answers expanded.

Start with the bakery in Lecture 1.1. Follow the same question from a recipe change to a population estimate and, eventually, a research proposal. The examples use fictional figures unless a source is identified. The lectures were incorporated from the [Public Health & Epidemiology repository](https://github.com/CorporalCupcake/public-health/tree/58aa7be).

**Mark as done:** each lecture has a button at the bottom, and the index has a tick circle per lecture. Progress is saved in the browser (`localStorage`), so it is per device and per browser, and clearing site data resets it.

## Lecture style

- Explain what the reader can observe or decide. Give the idea a name once its meaning is clear. Use the [teaching guide](../TEACHING-GUIDE.md) and Lectures 1.4 and 7.5 as examples.
- Keep the population, period, outcome and units consistent. When the question changes, explain which of these changes with it.
- Use a short calculation when it explains the method. Say where the numbers come from, why the denominator fits and what the answer means. Distinguish observations from model assumptions.
- Address the likely misreading in the main text. Explain what would change the conclusion and what the evidence leaves unresolved.
- Ask the reader to apply the idea to a slightly different situation. Give a worked answer and explain how to check it.

## Adding a lecture

1. Copy `lectures/_template.html` to `lectures/block-N/N-MM-short-slug.html`.
2. Write it. For maths, use `\( … \)` inline and `\[ … \]` for display equations.
3. For diagrams, use inline SVG in `<figure class="diagram">`. For an interactive, add `<div class="widget" data-widget="name">`, load `viz.js` and `widgets/N-MM.js` with `defer`, and register the widget with `Viz.register("name", fn)`. See lecture 1.11 for an example.
4. Run `python3 build.py` to link it from the index.
