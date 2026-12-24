// Add the same prediction and interpretation exercise to the four reading paths.
// Read the published outline so moving a lesson never reassigns its exercise.
import {readFile, writeFile} from 'node:fs/promises';
import {strict as assert} from 'node:assert';

const root = new URL('../', import.meta.url);
const read = path => readFile(new URL(path, root), 'utf8');
const data = async name => JSON.parse(await read('textbook/decisions/' + name + '.json'));
const units = await data('units');
const escape = value => value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const topics = {ai:'ai-machine-learning', bank:'banking-treasury', pm:'project-management', crypto:'blockchain-crypto-stablecoins'};

const help = [
  [/print\([a-zA-Z_]+ *- *[a-zA-Z_]+\)/, 'Subtract the second value from the first. Swapping them reverses the sign of the difference.'],
  [/print\([a-zA-Z_]+ *\/ *[a-zA-Z_]+\)/, 'The slash divides the first value by the second. The denominator tells you what one unit of the result refers to.'],
  [/print\([a-zA-Z_]+ *\* *[a-zA-Z_]+\)/, 'The star multiplies the two values. Check whether a percentage has already been written as a fraction.'],
  [/^\w+\s*,.*=/m, 'Match names and values by position on either side of the equals sign.'],
  [/\.count\(/,'count looks through the list and returns how often the requested value appears.'],
  [/\.index\(/,'index returns the position of the first match, counting from zero.'],
  [/\.pop\(/,'pop() removes and returns the last entry. A number calculated earlier stays unchanged.'],
  [/\.split\(/,'split() separates words at spaces and other whitespace.'],
  [/\{[^}]+:[^}]+\}/,'A dictionary pairs each key with a value. Use the key in brackets to retrieve that value.'],
  [/\.values\(/,'values() reads the values stored under the dictionary keys.'],
  [/\bin\b/,'Outside a loop, in checks membership. Adding not reverses the test.'],
  [/\bif\b/,'An if checks a condition. Trace what happens when the condition holds, then try a value that makes it fail.'],
  [/\bbreak\b/,'break immediately leaves the loop. Later items remain unprocessed.'],
  [/\b(?:or|and|not)\b/,'With true or false inputs, and needs both, or needs at least one and not reverses the result.'],
  [/!=/,'!= asks whether the two values differ.'],
  [/<=|>=/,'The equals sign in <= or >= means the boundary is included. For sets, <= checks that all members of the first set occur in the second.'],
  [/\babs\(/,'abs gives the distance from zero. Both −3 and 3 have distance 3.'],
  [/\brange\(/,'range(n) begins at zero and ends at n minus one.'],
  [/\bint\(/,'int converts True to 1 and False to 0.'],
  [/\bproduct\(/,'product with repeat=2 builds every ordered pair, including pairs with the same choice twice.'],
  [/\bceil\(/,'ceil rounds up to the next whole number if a fraction remains.'],
  [/\bmean\(/,'mean adds the observations and divides by their count.'],
  [/\bsqrt\(/,'sqrt returns the nonnegative number whose square gives the input.'],
  [/\bexp\(/,'exp(x) raises the constant e, about 2.718, to the power x.'],
  [/\blog\(/,'log(x) gives the power to which you raise e, about 2.718, to get x.'],
  [/\blambda\b/,'lambda i defines a short function. Try each possible i in the expression after the colon.'],
  [/\[::\-1\]/,'A step of −1 walks the list backwards.'],
  [/ & /,'Between sets, & keeps only entries that both contain.'],
  [/\bdef /,'def names a reusable calculation. Values enter through the parameters. return gives the result to the caller.'],
  [/\bfor /,'A for loop takes one item at a time. Inside sum, it contributes one value for each item.'],
  [/\bzip\(/,'zip pairs entries by position. The first entry in one list goes with the first in the other.'],
  [/\bset\(|\{[^:]+\}/,'A set keeps each distinct value once. The difference of two sets keeps what appears only in the first.'],
  [/\[.*?\]/,'Square brackets can hold a list or select an entry. List position 0 is first and −1 is last. A slice stops before its ending index.'],
  [/\ball\(/,'all requires every condition in the group to be true.'],
  [/\bmax\(|\bmin\(/,'max selects the largest and min the smallest. A key function supplies the value used for comparing entries.'],
  [/\blen\(/,'len counts the entries in a collection.'],
  [/\bsum\(/,'sum adds the values. When counting conditions, True contributes one and False contributes zero.'],
  [/\bround\(/,'round rounds the result. Its optional second argument specifies the number of decimal places.'],
  [/\*\*/,'The double star raises a number to a power.'],
  [/\/\//,'The double slash rounds the quotient down to a whole number.'],
  [/\+=|-=|\*=/,'An operator before the equals sign updates the existing value. For example, x += 1 increases x by one.'],
  [/\bkey=/,'The key function ranks candidates. The winning candidate itself is returned.']
];

function exercise(item) {
  const {scene, code, result, interpretation, misconception, reason} = item;
  assert.ok(scene && result && interpretation && misconception && reason && interpretation !== misconception);
  const answer = [...scene].reduce((n,c) => n + c.codePointAt(0), 0) % 2;
  const choices = answer ? [misconception, interpretation] : [interpretation, misconception];
  const boolean = ['True','False'].includes(result);
  const numeric = Number.isFinite(Number(result));
  const hints = help.filter(([condition]) => condition.test(code)).map(([,hint]) => '<p>'+escape(hint)+'</p>').join('');
  const step = code.split('\n').at(-1);
  const prompt = code && !item.question && step.startsWith('print(')
    ? 'Help reading <code>'+escape(step.slice(6,-1))+'</code>' : 'How to read these lines';
  const sample = code ? `<pre tabindex="0" aria-label="Python example"><code class="language-python">${escape(code)}</code></pre>
<details class="clues"><summary>${prompt}</summary>
<p>Start at the top. A single = assigns a value. Two equals signs test for equality. The last line prints the result.</p>
${hints}</details>` : '';
  return `<section class="trace" aria-labelledby="trace-title">
<h2 id="trace-title">${code ? 'Predict the result' : 'Work it out by hand'}</h2>
<p>${escape(scene)}</p>
${sample}
<form data-reason="${answer}" data-kind="${numeric ? 'number' : 'text'}" hidden>
<label>${boolean ? 'True or False?' : !code ? 'Your answer in numbers' : numeric ? 'What number does it print?' : 'What name does it print?'} <input type="text" name="guess" autocomplete="off" spellcheck="false" required></label>
<fieldset><legend>${escape(item.question || (code ? 'What does this calculation tell you?' : 'Which interpretation fits?'))}</legend>
${choices.map((choice,i) => `<label><input type="radio" name="reason" value="${i}"><span>${escape(choice)}</span></label>`).join('\n')}
</fieldset>
<button type="submit">Check both answers</button>
<span class="feedback" role="status"></span>
</form>
<details class="walkthrough"><summary>Check the reasoning</summary>
<p>${code ? 'The code prints' : 'The answer is'} <samp>${escape(result)}</samp>. ${escape(reason)}</p>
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
  const outline = await read(folder + '/index.html');
  const ai = course === 'ai';
  const blocks = outline.split(/id="unit-\d+"/).slice(1);
  assert.equal(blocks.length, units[course].length);
  for (const [u, block] of blocks.entries()) {
    const unit = units[course][u];
    const links = ai ? /<a class="entry" data-key="[^"]+" href="([^"]+)">/g : /<a href="([^"]+)"><small>\d+<\/small>/g;
    const files = [...block.matchAll(links)].map(m => m[1]);
    assert.ok(files.length);
    for (const [i, file] of files.entries()) {
      const path = folder + '/' + file;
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
