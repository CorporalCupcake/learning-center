import { copyFile, mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { basename, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const markdownModule = process.env.MARKED_MODULE;
const { Marked } = await import(markdownModule ? pathToFileURL(resolve(markdownModule)).href : 'marked');
const source = fileURLToPath(new URL('./conversational/', import.meta.url));
const destination = fileURLToPath(new URL('../conversational/', import.meta.url));
const title = 'AI and machine learning, from the example up';

const escape = (text) => String(text).replace(/[&<>"']/g, (character) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
})[character]);
const htmlName = (name) => name.replace(/\.md(?=$|[#?])/, '.html');
function lessonRenderer(headings) {
  const usedIds = new Set();
  return new Marked({
    renderer: {
      heading({ depth, text, tokens }) {
        const slug = text.toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'section';
        let id = slug;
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
      <a href="../../../index.html">Library</a>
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
for (const [index, entry] of entries.entries()) {
  const headings = [];
  const markdown = lessonRenderer(headings);
  const tokens = markdown.lexer(await fromMarkdown(entry.file));
  const first = tokens.shift();
  if (first?.type !== 'heading' || first.depth !== 1) {
    throw new Error(`Missing opening heading in ${entry.file}`);
  }
  const body = markdown.parser(tokens);
  const toc = headings.map(({ id, label }) => `<li><a href="#${id}">${escape(label)}</a></li>`).join('');
  const neighbor = (item, direction) => item ? `<a href="${htmlName(item.file)}" rel="${direction === 'Previous' ? 'prev' : 'next'}"><span>${direction}</span>${escape(item.label)}</a>` : '';
  const content = `<main id="main" class="shell reader">
    <div class="lesson-title"><h1>${escape(first.text)}</h1></div>
    <aside class="section-rail"><nav aria-label="On this page"><h2>On this page</h2><ul>${toc}</ul></nav></aside>
    <article class="prose">
      ${body}
      <nav class="neighbors" aria-label="Reading order">${neighbor(entries[index - 1], 'Previous')}${neighbor(entries[index + 1], 'Next')}</nav>
    </article>
  </main>`;
  await writeFile(resolve(destination, basename(htmlName(entry.file))), page(`${first.text} · AI and machine learning`, content));
}

const sections = entries.map(({ file, label, summary }) => `<li><a class="entry" href="${htmlName(file)}"><strong>${escape(label)}</strong><span class="entry-summary">${escape(summary)}</span></a></li>`).join('\n');
const home = `<main id="main" class="shell home">
    <div class="intro">
      <h1>AI and machine learning,<br> from the example up</h1>
      <p>Oak Street is listed at $410,000. Similar homes sold for about $350,000. You have time for one call this morning. Is Oak the right call?</p>
      <a class="start" href="${htmlName(entries[0].file)}">Start reading</a>
    </div>
    <section id="contents" aria-labelledby="contents-title">
      <div class="contents-header"><h2 id="contents-title">Contents</h2><a href="topic-index.csv" download>Download topic index</a></div>
      <ol class="entries">${sections}</ol>
    </section>
  </main>`;
await writeFile(resolve(destination, 'index.html'), page(title, home));
await copyFile(resolve(source, 'topic-index.csv'), resolve(destination, 'topic-index.csv'));
console.log(`Built ${entries.length} lessons and a contents page.`);
