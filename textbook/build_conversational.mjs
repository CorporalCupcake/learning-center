import { parse } from 'csv-parse/sync';
import katex from 'katex';
import { access, copyFile, mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { basename, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const markdownModule = process.env.MARKED_MODULE;
const { Marked } = await import(markdownModule ? pathToFileURL(resolve(markdownModule)).href : 'marked');
const source = fileURLToPath(new URL('./conversational/', import.meta.url));
const destination = fileURLToPath(new URL('../conversational/', import.meta.url));

const escape = (text) => String(text).replace(/[&<>"']/g, (character) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
})[character]);
const htmlName = (name) => name.replace(/\.md(?=$|[#?])/, '.html');
function lessonRenderer(headings, anchors = new Map()) {
  const usedIds = new Set();
  return new Marked({
    renderer: {
      heading({ depth, text, tokens }) {
        const slug = text.toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'section';
        let id = anchors.get(text) || slug;
        for (let suffix = 2; usedIds.has(id); suffix++) id = `${slug}-${suffix}`;
        usedIds.add(id);
        headings.push({ id, label: text });
        return `<h${depth} id="${id}">${this.parser.parseInline(tokens)}</h${depth}>\n`;
      },
      html({ text }) {
        return escape(text);
      },
      link({ href, title: tooltip, tokens }) {
        const cleanHref = /^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(href)
          && !/^https?:\/\//i.test(href) ? '#' : htmlName(href);
        const titleAttribute = tooltip ? ` title="${escape(tooltip)}"` : '';
        return `<a href="${escape(cleanHref)}"${titleAttribute}>${this.parser.parseInline(tokens)}</a>`;
      },
    },
  });
}

const page = (pageTitle, content) => `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escape(pageTitle)}</title>
  <link rel="stylesheet" href="reader.css">
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="shell header-row">
      <a class="wordmark" href="index.html">AI &amp; machine learning</a>
      <a href="index.html#contents">Contents</a>
      <a href="index.html#cases">Cases</a>
      <a href="topics.html">Search</a>
      <a href="../catalog.html">Original catalog</a>
      <a id="local-library" href="../../../index.html" hidden>Library</a>
      <script>if (location.protocol === 'file:') document.getElementById('local-library').hidden = false;</script>
    </div>
  </header>
  ${content}
</body>
</html>
`;

const fromMarkdown = (filename) => readFile(resolve(source, filename), 'utf8');
const readme = await fromMarkdown('README.md');
const mainLessons = [...readme.matchAll(/^\d+\. \[(.+?)\]\(([^)]+\.md)\) — (.+)$/gm)];
if (!mainLessons.length) throw new Error('No lessons found in the Markdown contents.');
const addenda = [
  { file: 'optimization-math.md', label: 'How far should we move the guess?', summary: 'Try four step sizes on the same two sales.' },
  { file: 'statistics-for-models.md', label: 'How much can two sales tell us?', summary: 'Compare two estimates on the same homes and measure uncertainty.' },
];
const entries = mainLessons.map(([, label, file, summary]) => ({ label, file, summary }));
const salesChapter = entries.findIndex(({ file }) => file === '02-from-data-to-models.md');
if (salesChapter < 0) throw new Error('The sales-table chapter should lead into the worked lessons.');
entries.splice(salesChapter + 1, 0, ...addenda);

const manuscriptNames = (await readdir(source)).filter((name) => name.endsWith('.md') && name !== 'README.md');
const sources = new Set(entries.map(({ file }) => file));
if (entries.length !== sources.size || manuscriptNames.length !== sources.size
  || !manuscriptNames.every((name) => sources.has(name))) {
  throw new Error('The reading order must include each manuscript exactly once.');
}

await mkdir(destination, { recursive: true });
const groups = JSON.parse(await readFile(resolve(source, '../collections.json'), 'utf8'));
const root = resolve(source, '../..');
const cases = JSON.parse(await readFile(resolve(source, '../cases.json'), 'utf8'));
const catalog = await readFile(resolve(root, 'assets/catalog.js'), 'utf8');
const lessons = [...catalog.matchAll(/\{file: "([^"]+)", module: "[^"]+", title: "([^"]+)", codes:/g)]
  .map(([, file, name]) => ({file, name, ...cases[file]}));
if (lessons.length !== 186 || new Set(lessons.map(item => item.file)).size !== Object.keys(cases).length) {
  throw new Error('Reconcile the case collection with the lesson catalog.');
}
const caseLink = lesson => 'case-' + lesson.file.replace(/\.html$/, '');
const starts = groups.map(group => lessons.findIndex(item => item.file === group.first));
const paths = groups.map((group, index) => {
  const chapter = entries.find(entry => entry.file.startsWith(group.chapter));
  const start = starts[index];
  if (!chapter || (index === 0 ? start !== 0 : start <= starts[index-1])) {
    throw new Error('Invalid chapter or starting case for ' + group.label);
  }
  const items = lessons.slice(start, starts[index + 1] ?? lessons.length);
  return { ...group, chapter, items, file: caseLink(items[0]) + '.html' };
});
const searchRows = [];
function outline(items) {
  return '<ul class="entries">' + items.map(item =>
    `<li${item.keywords ? ' data-terms="' + escape(item.keywords) + '"' : ''}><a class="entry" href="${item.file}"><strong>${escape(item.label)}</strong><span class="entry-summary">${escape(item.description)}</span></a></li>`
  ).join('\n') + '</ul>';
}
const savePage = (file, label, body) => writeFile(resolve(destination, file), page(label + ' · AI and machine learning', body).replace(/[ \t]+$/gm, ''));
for (const [index, path] of paths.entries()) {
  const parts = [];
  const links = [];
  for (const item of path.items) {
    const {question, example, answer, explanation, name, file} = item;
    if (![question, example, answer, explanation].every(Boolean)) throw new Error('Missing case for ' + file);
    await access(resolve(root, 'lessons', file));
    const id = caseLink(item);
    links.push(`<li><a href="#${id}">${escape(question)}</a></li>`);
    searchRows.push({label: question, description: name, keywords: [example,answer,explanation].join(' '), file: path.file + '#' + id});
    parts.push(`<section class="case" id="${id}">
      <h2>${escape(question)}</h2>
      <p>${escape(example)}</p>
      <p>${escape(answer)}</p>
      <p>${escape(explanation)}</p>
      ${item.source ? `<p class="practice"><a href="${escape(item.source)}">${escape(item.sourceLabel)}</a></p><br>` : ''}
      <a class="practice" href="../lessons/${file}">Original lesson · ${escape(name)}</a>
    </section>`);
  }
  const neighbor = (target, relation) => target
    ? `<a rel="${relation}" href="${target.file}"><span>${relation === 'prev' ? 'Previous' : 'Next'}</span>${escape(target.label)}</a>`
    : '<a href="index.html#cases">All cases</a>';
  await savePage(path.file, path.label, `<main id="main" class="shell reader">
    <div class="lesson-title"><a class="practice" href="${htmlName(path.chapter.file)}">Oak Street · ${escape(path.chapter.label)}</a><h1>${escape(path.label)}</h1></div>
    <aside class="section-rail"><nav aria-label="Questions"><ul>${links.join('')}</ul></nav></aside>
    <article class="prose">${parts.join('\n')}
    <section class="exercise"><h2>Try it yourself</h2><p>${escape(path.exercise)}</p>
    <details><summary>Check your answer</summary><p>${escape(path.solution)}</p></details></section>
    <nav class="neighbors">${neighbor(paths[index-1],'prev')}${neighbor(paths[index+1],'next')}</nav>
    </article></main>`);
}

const topics = parse(await fromMarkdown('topic-index.csv'), {columns: true, skip_empty_lines: true});
const references = new Map();
for (const row of topics) {
  const manuscript = row['Original manuscript'];
  if (!/^\.\.\/chapters\/\d{2}\.md$/.test(manuscript)) throw new Error(manuscript);
  if (!references.has(manuscript)) references.set(manuscript, []);
  references.get(manuscript).push(row);
}
const subjectList = [];
for (const [manuscript, rows] of references) {
  const lines = (await fromMarkdown(manuscript)).split(/\r?\n/);
  const file = 'reference-' + htmlName(basename(manuscript));
  const label = lines[0].replace(/^# Chapter \d+: /, '');
  const sections = new Map();
  for (const row of rows) {
    const line = Number(row['Section line']);
    if (lines[line-1] !== '## ' + row['Original section']) throw new Error('Stale index ' + row['Original ID']);
    const id = 'section-' + line;
    sections.set(line, id);
    subjectList.push({label: row.Topic, description: row['Original section'], file: file + '#' + id});
  }
  const math = [];
  const markdown = lines.join('\n').replace(/\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g, (token, block, inline) => {
    const html = katex.renderToString((block || inline).trim(), {output:'mathml', displayMode: Boolean(block), strict:'ignore'});
    return 'MATHPLACEHOLDER' + (math.push(html)-1) + 'END';
  });
  const anchors = new Map([...sections].map(([line,id]) => [lines[line-1].slice(3), id]));
  const renderer = lessonRenderer([], anchors);
  const tokens = renderer.lexer(markdown);
  tokens.shift();
  const withAnchors = renderer.parser(tokens).replace(/MATHPLACEHOLDER(\d+)END/g, (_, i) => math[i]);
  for (const id of sections.values()) {
    if (!withAnchors.includes('id="' + id + '"')) throw new Error('Unresolved anchor in ' + manuscript + ' ' + id);
  }
  const menu = [...sections].sort(([a],[b]) => a-b).map(([line,id]) =>
    `<li><a href="#${id}">${escape(lines[line-1].slice(3))}</a></li>`).join('');
  await savePage(file, label, `<main id="main" class="shell reader">
    <div class="lesson-title"><a href="topics.html">Topic index</a><h1>${escape(label)}</h1></div>
    <aside class="section-rail"><nav aria-label="Sections"><ul>${menu}</ul></nav></aside>
    <article class="prose reference">${withAnchors}</article></main>`);
}
await savePage('topics.html', 'Find a topic', `<main id="main" class="shell home">
  <div class="intro"><h1>Find a topic</h1>
  <p>Search the worked cases and the original textbook sections.</p>
  <label for="query">Topic or question</label>
  <input type="search" id="query" placeholder="Try SQL, Arabic, or gradient descent">
  <p id="matches" role="status"></p></div>
  <section><h2>Worked cases</h2>${outline(searchRows)}</section>
  <section><h2>Textbook topics</h2>${outline(subjectList)}</section>
  <script src="search.js"></script></main>`);
for (const [index, entry] of entries.entries()) {
  const headings = [];
  const markdown = lessonRenderer(headings);
  const tokens = markdown.lexer(await fromMarkdown(entry.file));
  const first = tokens.shift();
  if (first?.type !== 'heading' || first.depth !== 1) {
    throw new Error(`Missing opening heading in ${entry.file}`);
  }
  const body = markdown.parser(tokens);
  const related = paths.filter(path => path.chapter === entry || (entry.file === 'optimization-math.md' && path === paths[0]));
  const toc = headings.map(({ id, label }) => `<li><a href="#${id}">${escape(label)}</a></li>`).join('');
  const neighbor = (item, direction) => item ? `<a href="${htmlName(item.file)}" rel="${direction === 'Previous' ? 'prev' : 'next'}"><span>${direction}</span>${escape(item.label)}</a>` : '';
  const content = `<main id="main" class="shell reader">
    <div class="lesson-title"><h1>${escape(first.text)}</h1></div>
    <aside class="section-rail"><nav aria-label="On this page"><h2>On this page</h2><ul>${toc}</ul></nav></aside>
    <article class="prose">
      ${body}
      ${related.length ? '<div class="related"><h2>Try another case</h2>' + outline(related) + '</div>' : ''}
      <nav class="neighbors" aria-label="Reading order">${neighbor(entries[index - 1], 'Previous')}${neighbor(entries[index + 1], 'Next')}</nav>
    </article>
  </main>`;
  await writeFile(resolve(destination, basename(htmlName(entry.file))), page(`${first.text} · AI and machine learning`, content));
}

function courseHome(prefix) {
  const route = prefix ? '' : '../';
  const first = prefix + htmlName(entries[0].file);
  const story = entries.map(({file, label, summary}) =>
    `<li><a class="entry" href="${prefix + htmlName(file)}"><strong>${escape(label)}</strong><span class="entry-summary">${escape(summary)}</span></a></li>`
  ).join('\n');
  const collections = paths.map(path => ({...path, file: prefix + path.file}));
  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI from One House Listing · Conversational course</title>
  <link rel="stylesheet" href="${prefix}reader.css">
  <link rel="stylesheet" href="${prefix}home.css">
  <script defer src="${prefix}home.js"></script>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="mast">
  <nav class="wrap" aria-label="Course navigation">
    <a class="brand" href="index.html">AI &amp; machine learning</a>
    <a href="${prefix}topics.html">Search topics</a>
    <a href="${route}catalog.html">Original catalog</a>
    <a href="${route}study-plan.html">Study plan</a>
    <a id="local-library" href="${route}../../index.html" hidden>Library</a>
  </nav>
</header>
<main id="main" class="wrap">
  <div class="opening">
    <div>
      <p class="edition">Conversational course</p>
      <h1>AI from one<br><em>house listing</em></h1>
      <p class="lead">Which home would you check first? Follow that decision from a simple price estimate to a working AI assistant.</p>
      <a class="start" href="${first}">Start the first lesson →</a>
    </div>
    <section class="demo" aria-labelledby="question">
      <h2 id="question">You have time for one call.</h2>
      <p>Pick the asking price furthest from nearby sales.</p>
      <div class="comparison" aria-hidden="true"><span>Listing</span><span>Asking</span><span>Nearby sales</span></div>
      <button class="listing" data-gap="60000" aria-pressed="false" aria-label="Oak Street, asking $410,000, nearby sales $350,000"><span>Oak Street</span><span>$410,000</span><span>$350,000</span></button>
      <button class="listing" data-gap="20000" aria-pressed="false" aria-label="Pine Street, asking $470,000, nearby sales $450,000"><span>Pine Street</span><span>$470,000</span><span>$450,000</span></button>
      <p id="feedback" aria-live="polite">Choose a listing to check your reasoning.</p>
    </section>
  </div>
  <nav class="paths" aria-label="Browse course">
    <a href="#contents">Story lessons <span>${entries.length}</span></a>
    <a href="#cases">Worked cases <span>${lessons.length}</span></a>
  </nav>
  <section id="contents" aria-label="Story lessons"><ol class="entries">${story}</ol></section>
  <section id="cases" aria-label="Worked cases">${outline(collections)}</section>
  <footer><a href="${prefix}topics.html">Search the textbook and cases</a><a href="${prefix}topic-index.csv" download>Download topic index</a></footer>
</main>
</body>
</html>\n`;
}
await writeFile(resolve(destination, 'index.html'), courseHome(''));
await writeFile(resolve(root, 'index.html'), courseHome('conversational/'));
await copyFile(resolve(source, 'topic-index.csv'), resolve(destination, 'topic-index.csv'));
console.log(`Built ${entries.length} story lessons, ${lessons.length} cases and ${topics.length} topic links.`);
