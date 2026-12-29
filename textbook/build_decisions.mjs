// Add the same prediction and interpretation exercise to the four reading paths.
// Read the published outline so moving a lesson never reassigns its exercise.
import {readFile, writeFile} from 'node:fs/promises';
import {strict as assert} from 'node:assert';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const root = new URL('../', import.meta.url);
const read = path => readFile(new URL(path, root), 'utf8');
const data = async name => JSON.parse(await read('textbook/decisions/' + name + '.json'));
const units = await data('units');
const escape = value => value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const topics = {ai:'ai-machine-learning', bank:'banking-treasury', pm:'project-management', crypto:'blockchain-crypto-stablecoins'};

function exercise(item) {
  const {scene, result, interpretation, misconception, reason} = item;
  assert.ok(!item.code, 'Prediction questions must be self-contained');
  assert.ok(scene && result && interpretation && misconception && reason && interpretation !== misconception);
  const answer = [...scene].reduce((n,c) => n + c.codePointAt(0), 0) % 2;
  const choices = answer ? [misconception, interpretation] : [interpretation, misconception];
  const boolean = ['True','False'].includes(result);
  const numeric = Number.isFinite(Number(result));
  const answerText = boolean ? (result === 'True' ? 'Yes' : 'No') : result;
  return `<section class="trace" aria-labelledby="trace-title">
<h2 id="trace-title">Check your reasoning</h2>
<p>${escape(scene)}</p>
<form data-reason="${answer}" data-kind="${numeric ? 'number' : 'text'}" hidden>
<label>${boolean ? 'Yes or no?' : numeric ? 'Your answer in numbers' : 'Your answer'} <input type="text" name="guess" autocomplete="off" spellcheck="false" required></label>
<fieldset><legend>${escape(item.question || 'Which explanation fits?')}</legend>
${choices.map((choice,i) => `<label><input type="radio" name="reason" value="${i}"><span>${escape(choice)}</span></label>`).join('\n')}
</fieldset>
<button type="submit">Check both answers</button>
<span class="feedback" role="status"></span>
</form>
<details class="walkthrough"><summary>See the worked answer</summary>
<p>The answer is <samp>${escape(answerText)}</samp>. ${escape(reason)}</p>
<p><strong>${escape(interpretation)}</strong></p></details>
</section>`;
}

function insert(html, key, anchor, content) {
  const part = `<!-- decision:${key} -->${content}<!-- /decision:${key} -->\n`;
  const pos = html.indexOf(anchor);
  assert.ok(pos >= 0, key + ' missing ' + anchor);
  return html.slice(0, pos) + part + html.slice(pos);
}

for (const [course, folder] of Object.entries(topics)) {
  const cards = await data(course);
  const outline = await read('courses/' + folder + '/index.html');
  const ai = course === 'ai';
  const blocks = outline.split(/id="unit-\d+"/).slice(1);
  assert.equal(blocks.length, units[course].length);
  for (const [u, block] of blocks.entries()) {
    const unit = units[course][u];
    const links = ai ? /<a class="entry" data-key="[^"]+" href="([^"]+)">/g : /<a href="([^"]+)"><small>\d+<\/small>/g;
    const files = [...block.matchAll(links)].map(m => m[1]);
    assert.ok(files.length);
    for (const [i, file] of files.entries()) {
      const path = 'courses/' + folder + '/' + file;
      const card = cards[file];
      assert.ok(card, 'Missing exercise for ' + path);
      delete cards[file];
      const prefix = file.includes('/') ? '../../' : '../';
      const old = await read(path);
      let html = old.replace(/<!-- decision:(\w+) -->[\s\S]*?<!-- \/decision:\1 -->\n/g,'');
      html = insert(html, 'assets', '</head>', `<link rel="stylesheet" href="${prefix}assets/trace.css">
<script defer src="${prefix}assets/trace.js"></script>`);
      if (i === 0) {
        const start = ai ? html.match(/<article class="prose[^"]*">/)[0] : '</h1>';
        html = html.replace(start, start + `<!-- decision:map --><ol class="unit-map" aria-label="In this unit">${unit.route.map((step,j) => `<li><b>${j+1}</b> ${escape(step)}</li>`).join('')}</ol><!-- /decision:map -->\n`);
      }
      const end = ai ? '<button class="done-btn"' : html.includes('<details class="source-notes"') ? '<details class="source-notes"' : '<footer';
      let material = exercise(card);
      if (i === files.length - 1) material += `
<div class="unit-test">
<h2>Unit ${u+1} challenge</h2>
<p>${escape(unit.challenge)}</p>
<details><summary>Compare your decision</summary><p>${escape(unit.answer)}</p></details>
</div>`;
      html = insert(html, 'case', end, material);
      if (old !== html) await writeFile(new URL(path, root), html);
    }
  }
  assert.deepEqual(Object.keys(cards), []);
}

execFileSync('python3', [fileURLToPath(new URL('textbook/build_tutoring.py', root)),
  ...Object.values(topics)], {stdio: 'inherit'});
