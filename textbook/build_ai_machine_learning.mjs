import { plan } from './course-plan.mjs';
import { parse } from 'csv-parse/sync';
import katex from 'katex';
import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { basename, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const markdownModule = process.env.MARKED_MODULE;
const { Marked } = await import(markdownModule ? pathToFileURL(resolve(markdownModule)).href : 'marked');
const source = fileURLToPath(new URL('./ai-machine-learning/', import.meta.url));
const destination = fileURLToPath(new URL('../ai-machine-learning/', import.meta.url));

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
  <script src="../assets/catalog.js"></script>
  <script defer src="reading.js"></script>
</head>
<body>
<script src="../assets/courses.js" data-course="ai-machine-learning"></script>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="shell header-row">
      <a class="wordmark" href="index.html">AI &amp; Machine Learning</a>
      <a href="index.html#contents">Contents</a>
      <a href="topics.html">Search</a>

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
const names = new Map([...catalog.matchAll(/\{file: "([^"]+)", module: "[^"]+", title: "([^"]+)", codes:/g)]
  .map(([, file, name]) => [file, name]));
const ids = JSON.parse(await readFile(resolve(source, '../lesson-ids.json'), 'utf8'));
const lessons = ids.map(file => ({file, name: names.get(file), ...cases[file]}));
if (lessons.length !== 186 || new Set(lessons.map(item => item.file)).size !== Object.keys(cases).length) {
  throw new Error('Reconcile the case collection with the lesson catalog.');
}

const readJSON = async file => JSON.parse(await readFile(resolve(source, '..', file), 'utf8'));
const transfers = await readJSON('transfers.json');
const dialogues = await readJSON('dialogues.json');
const conversations = await readJSON('chapter-dialogues.json');
const introductions = await readJSON('chapter-openings.json');
const examples = new Map(Object.entries(await readJSON('section-examples.json')));
const topics = parse(await fromMarkdown('topic-index.csv'), {columns: true, skip_empty_lines: true});
const topicIds = new Set(topics.map(r => r['Original ID']));
if (topicIds.size !== topics.length || topicIds.size !== 1225) throw new Error('Check topic IDs against the original index.');

const units = [];
const sequence = [];
const searchRows = [];
const topicRows = [];
const moved = [];
const practice = lessons.map(item => ({
  ...item, key: item.file, file: 'practice/' + item.file,
  label: item.question, summary: item.name
}));
// Heading edits must preserve section links already stored in reading progress.
const workshopAnchors = {
  neighbors: new Map([['Does the same choice work for another home?', 'a-tiny-trial']]),
  pilot: new Map([['What can the checked homes tell us?', 'what-would-you-report-before-seeing-the-answers']])
};
const renderMarkdown = (text, anchors) => {
  const headings = [];
  const markdown = lessonRenderer(headings, anchors);
  const tokens = markdown.lexer(text);
  const first = tokens.shift();
  if (first?.type !== 'heading' || first.depth !== 1) throw new Error('Missing lesson title');
  return {label: first.text, body: markdown.parser(tokens), headings};
};

async function chapter(id) {
  const file = 'reference-' + id + '.html';
  const manuscript = '../chapters/' + id + '.md';
  const rows = topics.filter(r => r['Original manuscript'] === manuscript);
  const lines = (await fromMarkdown(manuscript)).split(/\r?\n/);
  // The original line numbers are permanent bookmark IDs. Match the headings
  // themselves so a new paragraph cannot move an existing link.
  const titles = lines.filter(line => line.startsWith('## '));
  const indexed = new Set(titles);
  if (indexed.size !== titles.length) throw new Error('Duplicate section in ' + manuscript);
  const anchors = new Map();
  for (const row of rows) {
    const line = Number(row['Section line']);
    const title = row['Original section'];
    if (!indexed.has('## ' + title)) throw new Error('Stale index ' + row['Original ID']);
    anchors.set(title, 'section-' + line);
  }
  const math = [];
  const markdown = lines.join('\n').replace(/\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g, (token, block, inline) => {
    const html = katex.renderToString((block || inline).trim(), {output:'mathml', displayMode: Boolean(block), strict:'ignore'});
    return 'MATHPLACEHOLDER' + (math.push(html)-1) + 'END';
  });
  const {body, headings} = renderMarkdown(markdown, anchors);
  const withExamples = body.replace(/(<h2 id="[^"]+">)(\d+\.\d+) (.*?<\/h2>)/g, (heading, start, section, title) => {
    const example = examples.get(section);
    if (!example) throw new Error('Missing introduction for section ' + section);
    examples.delete(section);
    return start + section + ' ' + title + '<p class="worked">' + escape(example) + '</p>';
  });
  const content = withExamples.replace(/MATHPLACEHOLDER(\d+)END/g, (_, i) => math[i]);
  const [label, example, explanation, exercise, solution] = introductions[id];
  const summary = lines[0].replace(/^# Chapter \d+: /, '');
  for (const row of rows) {
    const target = anchors.get(row['Original section']);
    if (!content.includes('id="' + target + '"')) throw new Error('Unresolved anchor ' + row['Original ID']);
    (transfers[file] ? moved : topicRows).push({label: row.Topic, description: row['Original section'], file: file + '#' + target, keywords: row['Original ID']});
  }
  const methods = content.slice(content.indexOf('<h2'));
  const sections = [];
  const wrapper = transfers[file] ? 'div' : 'section';
  const reading = methods.replace(/<h2 id="([^"]+)">([0-9.]+) (.*?)<\/h2>([\s\S]*?)(?=<h2 |$)/g,
    (_, anchor, number, title, text) => {
      const lead = text.match(/^<p class="worked">.*?<\/p>/)?.[0] || '';
      // Keep the original anchor while exposing the explanation in the reading path.
      const section = headings.find(h => h.id === anchor);
      sections.push({id: anchor, label: section.label.replace(/^[0-9.]+ /, '')});
      return `<${wrapper} class="method" id="${anchor}">${lead}
        <h2>${title}</h2>${text.slice(lead.length)}</${wrapper}>\n`;
    });
  if (!transfers[file]) {
    const [why, reasoning, variation, answer] = conversations[id];
    const questions = [{id:'why', label:why}, {id:'change', label:variation},
      {id:'try', label:'Try it yourself'}, {id:'methods', label:summary}, ...sections];
    return {file, label, summary, headings:questions,
      searchTerms:headings.map(h=>h.label),
      body:`<p>${escape(example)}</p>
        <h2 id="why">${escape(why)}</h2><p>${escape(reasoning)}</p>
        <p>${escape(explanation)}</p>
        <h2 id="change">${escape(variation)}</h2><p>${escape(answer)}</p>
        <div id="try">${check({exercise, solution})}</div>
        <h2 id="methods">${escape(summary)}</h2>
        <details class="objectives"><summary>Background and learning goals</summary>${content.slice(0,content.indexOf('<h2'))}</details>
        ${reading}`};
  }
  // These chapters have their own place in the receiving course. Keep the
  // public anchors, but leave the old manuscript numbering out of the reading.
  return {file, label, summary, headings,
    body: `<p>${escape(example)}</p><p>${escape(explanation)}</p>
       <details class="objectives"><summary>Background and learning goals</summary>${content.slice(0,content.indexOf('<h2'))}</details>
       ${reading}`, exercise, solution};
}

for (const [prefix, title, intro, ...parts] of plan) {
  const unit = {title, intro, number: units.length + 1, items: []};
  units.push(unit);
  const start = entries.find(e => e.file.startsWith(prefix));
  for (const part of [start, ...parts]) {
    let item;
    if (typeof part === 'number') item = practice[part-1];
    else if (typeof part === 'object') {
      item = {...part, ...renderMarkdown(await fromMarkdown(part.file)), file: htmlName(part.file)};
    } else if (/^\d\d$/.test(part)) item = await chapter(part);
    else {
      const md = await fromMarkdown('../workshops/' + part + '.md');
      const [summary, ...text] = md.trim().split('\n');
      item = {...renderMarkdown(text.join('\n').trim(), workshopAnchors[part]), file: part + '.html', summary};
      if (['learn','base-rates','audit','review','forecast-replay','attention-weights','spread'].includes(part)) {
        const last = item.body.lastIndexOf('<h2', item.body.indexOf('<h2 id="check-your-reasoning"') - 1);
        if (last === -1) throw new Error('Missing experiment location in ' + part);
        item.body = item.body.slice(0, last) + `<div hidden class="experiment" data-experiment="${part}"></div>` + item.body.slice(last);
      }
      const answer = '<h2 id="check-your-reasoning">Check your reasoning</h2>';
      if (item.body.includes(answer)) {
        item.body = item.body.replace(answer, '<details class="exercise" id="check-your-reasoning"><summary>Check your reasoning</summary>') + '</details>';
      }
    }
    item.number = sequence.length + 1;
    item.unit = unit;
    unit.items.push(item);
    sequence.push(item);
  }
}
const external = new Map();
for (const [file, target] of Object.entries(transfers)) {
  if (file.startsWith('reference-')) external.set(target, await chapter(file.slice(10,12)));
}
if (examples.size) throw new Error('Missing example headings ' + [...examples.keys()].join(', '));
if (new Set(sequence.map(x => x.file)).size !== sequence.length ||
    ![...practice.filter(x => !transfers[x.key]), ...entries.map(e => ({file: htmlName(e.file)}))].every(x => sequence.some(y => y.file === x.file)) ||
    topicRows.length + moved.length !== topics.length || sequence.some(x => transfers[x.key] || transfers[x.file])) throw new Error('Some lessons are missing or repeated.');

const write = (file, html) => writeFile(resolve(destination, file), html.replace(/[ \t]+$/gm, ''));
const savePage = (file, label, body) => write(file, page(label + ' · AI and machine learning', body));
const outline = items => '<ul class="entries">' + items.map(item =>
  `<li data-terms="${escape(item.keywords || '')}"><a class="entry" href="${item.file}"><strong>${escape(item.label)}</strong><span class="entry-summary">${escape(item.description)}</span></a></li>`
).join('\n') + '</ul>';

// Old shared bookmarks keep working. No second edition of the lessons is built.
const starts = groups.map(g => practice.findIndex(item => item.key === g.first));
if (starts[0] !== 0 || starts.some((n,i) => i > 0 && n <= starts[i-1])) throw new Error('Check lesson groups');
for (const [i, group] of groups.entries()) {
  const members = practice.slice(starts[i], starts[i + 1] ?? practice.length);
  const remaining = members.filter(x => !transfers[x.key]);
  const last = transfers[group.first] ? members.at(-1) : remaining.reduce((a,b) => a.number > b.number ? a : b);
  Object.assign(last, {exercise: group.exercise, solution: group.solution});
  const targets = members.map((x, j) => {
    const target = transfers[x.key];
    const href = target ? '../' + target : x.file;
    // PM examples are now inside optional panels. Open the requested example directly.
    const anchor = target?.startsWith('project-management/') ? '#applied-' + (starts[i] + j + 1) : '';
    return `<a id="case-${x.key.slice(0,-5)}" href="${href}${anchor}">${escape(x.label)}</a>`;
  });
  await write('case-' + group.first, `<!doctype html>
<html lang="en"><meta charset="utf-8"><title>${escape(group.label)}</title>
<p>These examples are now part of the lessons.</p>
${targets.join('<br>\n')}
<script>
const target = document.getElementById(location.hash.slice(1)) || document.querySelector('a');
location.replace(target.href);
</script></html>
`);
}

const unitLink = item => `<a href="${item.key ? '../' : ''}index.html#unit-${item.unit.number}">Unit ${item.unit.number} · ${escape(item.unit.title)}</a>`;
function check(item) { return item.exercise ? `<section class="exercise"><h2>Try it yourself</h2><p>${escape(item.exercise)}</p>
    <details><summary>Check your answer</summary><p>${escape(item.solution)}</p></details></section>` : ''; }
function neighbors(item) {
  const link = (to, rel, direction) => {
    const prefix = item.key ? '../' : '';
    const href = prefix + (to ? to.file : 'index.html#contents');
    return `<a class="pn ${rel}" rel="${rel}" href="${href}"><span class="k">${to ? direction : 'Contents'}</span><span class="t">${to ? escape(to.label) : 'Return to the course'}</span></a>`;
  };
  return `<nav class="neighbors pn-row" aria-label="Reading order">${link(sequence[item.number-2], 'prev', 'Previous')}${link(sequence[item.number], 'next', 'Next')}</nav>`;
}

function region(html, key, content) {
  const start = '<!-- ' + key + ' -->', end = '<!-- /' + key + ' -->';
  const a = html.indexOf(start), b = html.indexOf(end);
  if (a < 0 || b <= a) throw new Error('Missing generated block ' + key);
  return html.slice(0,a) + start + '\n' + content + '\n' + html.slice(b);
}
function cite(item) {
  return item.source ? `<p><a href="${escape(item.source)}">${escape(item.sourceLabel)}</a></p>` : '';
}
async function forward(file, href) {
  await write(file, `<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Lesson moved</title>
<a href="${href}">Continue to the lesson</a>
<script>const link = document.querySelector('a'); if (!link.hash) link.hash = location.hash; location.replace(link.href);</script></html>
`);
}
// These topics now live inside the corresponding Banking and PM lessons.
// Keep the original anchors and bookmarked URLs working across the migration.
for (const [i, item] of practice.entries()) {
  const target = transfers[item.key];
  if (!target) continue;
  if (names.has(item.key)) throw new Error('Transferred lesson in AI catalogue');
  const path = resolve(root, target);
  const intro = [item.example,item.answer,item.explanation].map(p => `<p>${escape(p)}</p>`).join('\n');
  const html = region(await readFile(path, 'utf8'), 'example-' + (i+1), intro);
  await writeFile(path, region(html, 'solution-' + (i+1), check(item) + cite(item)));
  await forward(item.file, '../../' + target + '#applied-' + (i+1));
}
for (const [target, item] of external) {
  const path = resolve(root, target);
  const body = `<div class="reading">${item.body}</div>${check(item)}`;
  await writeFile(path, region(await readFile(path,'utf8'), 'chapter-' + item.file.slice(10,12),body));
  await forward(item.file, '../' + target);
}
await forward('09-security-governance-and-banking.html','09-ai-safety-and-fairness.html');
await forward('10-explain-it-and-deliver-it.html','10-reproducing-results.html');
await forward('reference-36.html', '../project-management/decision-brief.html#decision');

async function integrate(item, position) {
  let html = await readFile(resolve(destination, item.file), 'utf8');
  const [why, reasoning, question, solution, ...pairs] = dialogues[item.key];
  if (!pairs.length || pairs.length % 2 || !pairs.every(Boolean)) throw new Error('Incomplete follow-up in ' + item.key);
  const followups = [];
  for (let i = 0; i < pairs.length; i += 2) {
    followups.push({id: i ? 'further-' + (i / 2 + 1) : 'further', prompt: pairs[i], reply: pairs[i + 1]});
  }
  const header = page(item.label + ' · AI and machine learning','').split('</head>')[0]
    .replaceAll('../assets/', '../../assets/').replace('href="reader.css"', 'href="../reader.css"')
    .replace('src="reading.js"', 'src="../reading.js"');
  html = region(html,'course:page', header + '\n<link rel="stylesheet" href="../../assets/applications.css">');
  html = region(html, 'course:lesson', `</head>
<body>
<script src="../../assets/courses.js" data-course="ai-machine-learning"></script>
<header class="site-header"><div class="shell header-row">
<a class="wordmark" href="../index.html">AI &amp; Machine Learning</a>
<a href="../index.html#contents">Contents</a><a href="../topics.html">Search</a>
</div></header>
<main id="main" class="shell reader">
<div class="lesson-title">${unitLink(item)}<p>${position}</p><h1>${escape(item.label)}</h1></div>
<aside class="section-rail"><nav aria-label="On this page"><ul>
<li><a href="#reason">${escape(why)}</a></li>
${followups.map(({id, prompt}) => `<li><a href="#${id}">${escape(prompt)}</a></li>`).join('\n')}
<li><a href="#try">Try it yourself</a></li>
<li><a href="#calculation">Apply the method</a></li>
</ul></nav></aside>
<article class="prose">
<p>${escape(item.example)}</p>
<p>${escape(item.answer)}</p>
<h2 id="reason">${escape(why)}</h2>
<p>${escape(reasoning)}</p>
<p>${escape(item.explanation)}</p>
${followups.map(({id, prompt, reply}) => `<h2 id="${id}">${escape(prompt)}</h2><p>${escape(reply)}</p>`).join('\n')}
<section class="exercise" id="try"><h2>Try it yourself</h2><p>${escape(question)}</p>
<details><summary>Check your reasoning</summary><p>${escape(solution)}</p></details></section>
<div class="application" id="calculation"><h2>${escape(item.name)}</h2>`);
  html = region(html, 'course:end', `</div>
${check(item)}${cite(item)}
<button class="done-btn" type="button" hidden></button>
${neighbors(item)}
</article></main>`);
  await write(item.file, html);
}

for (const item of sequence) {
  const position = `Lesson ${item.number} of ${sequence.length}`;
  searchRows.push({file: item.file, label: item.label, description: position + ' · ' + item.summary,
    keywords: [item.example, item.answer, item.explanation, item.unit.title, ...(item.searchTerms || []), ...(dialogues[item.key] || []), ...(item.headings || []).map(h=>h.label)].join(' ')});
  if (item.key) {
    await integrate(item, position);
    continue;
  }
  const toc = item.headings.map(({id,label}) => `<li><a href="#${id}">${escape(label)}</a></li>`).join('');
  await savePage(item.file, item.label, `<main id="main" class="shell reader">
    <div class="lesson-title">${unitLink(item)}<p>${position}</p><h1>${escape(item.label)}</h1></div>
    <aside class="section-rail"><nav aria-label="On this page"><h2>On this page</h2><ul>${toc}</ul></nav></aside>
    <article class="prose reference">
      ${item.body}
      ${check(item)}
      <button class="done-btn" type="button" hidden></button>
      ${neighbors(item)}
    </article></main>`);
}
await savePage('topics.html', 'Find a topic', `<main id="main" class="shell home">
  <div class="intro"><h1>Find a topic</h1><p>Jump to a lesson or the exact section that explains a concept.</p>
  <label for="query">Topic or question</label>
  <input type="search" id="query" placeholder="Try SQL, Arabic, or gradient descent">
  <p id="matches" role="status"></p></div>
  <details data-topic-group><summary>Lessons (${sequence.length})</summary>${outline(searchRows)}</details>
  <details data-topic-group><summary>Sections by topic (${topicRows.length.toLocaleString('en-US')})</summary>${outline(topicRows)}</details>
  <script src="search.js"></script></main>`);

function courseHome() {
  const first = sequence[0].file;
  const contents = units.map(unit => `<details class="unit" id="unit-${unit.number}">
    <summary><span class="unit-number">Unit ${unit.number}</span><strong>${escape(unit.title)}</strong>
    <span class="counts">${unit.items.length} lessons <span class="completed"></span></span></summary>
    <p class="unit-intro">${escape(unit.intro)}</p>
    <ol class="entries" start="${unit.items[0].number}">${unit.items.map(item =>
    `<li><a class="entry" data-key="${item.key || item.file}" href="${item.file}"><span class="number">${item.number}</span><span><strong>${escape(item.label)}</strong><span class="entry-summary">${escape(item.summary)}</span></span></a></li>`
  ).join('\n')}</ol></details>`).join('\n');

  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>AI &amp; Machine Learning · Learning Center</title>
  <link rel="stylesheet" href="reader.css">
  <link rel="stylesheet" href="home.css">
  <script src="../assets/catalog.js"></script>
  <script defer src="home.js"></script>
</head>
<body>
<script src="../assets/courses.js" data-course="ai-machine-learning"></script>
<a class="skip-link" href="#main">Skip to content</a>
<header class="mast">
  <nav class="wrap" aria-label="Course navigation">
    <a class="brand" href="index.html">AI &amp; Machine Learning</a>
    <a href="topics.html">Search topics</a>
  </nav>
</header>
<main id="main" class="wrap">
  <div class="opening">
    <div>
      <h1>AI &amp;<br><em>Machine Learning</em></h1>
      <p class="lead">Start with two house prices. Clean the data, build a model, test an assistant and check your results on examples the model has never seen.</p>
      <a class="start" href="${first}">Start the first lesson →</a>
      <a id="resume" hidden></a>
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
  <p class="ds-route">Start with <a href="#unit-1">data science and statistics</a> by hand. Explore <a href="#unit-4">experiments and uncertainty</a> or <a href="#unit-8">time series and forecasting</a>.</p>
  <p>At the end of each lesson, predict an outcome and explain why. Each unit closes with a new decision and a worked answer.</p>
  <section id="contents">
    <div class="contents-header"><h2>Course outline</h2><span>${sequence.length} lessons <span id="completed"></span></span></div>
    ${contents}
  </section>
  <footer><a href="topics.html">Find a topic</a><a href="topic-index.csv" download>Download the topic index</a></footer>
</main>
</body>
</html>\n`;
}
await write('index.html', courseHome());
const csvCell = v => '"' + String(v).replaceAll('"','""') + '"';
const csv = [['Topic','Original ID','Lesson','Unit','Section','Location'], ...topics.filter(row => !transfers['reference-' + basename(row['Original manuscript'], '.md') + '.html']).map(row => {
  const link = 'reference-' + basename(row['Original manuscript'], '.md') + '.html';
  const item = sequence.find(x => x.file === link);
  return [row.Topic,row['Original ID'],item.number,item.unit.title,row['Original section'],link + '#section-' + row['Section line']];
})];
await write('topic-index.csv', csv.map(row => row.map(csvCell).join(',')).join('\n') + '\n');
console.log(`Built ${units.length} units, ${sequence.length} lessons and ${topicRows.length} AI topics and ${moved.length} topics transferred to other courses.`);

// Apply the shared lesson checks after all course regions have been updated.
await import("./build_decisions.mjs");
