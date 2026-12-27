// Check the actual LaTeX and the exact KaTeX version shipped for offline use.
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import katex from '../public-health-epidemiology/assets/vendor/katex/katex.min.js';

const course = new URL('../quantum-computing/', import.meta.url);
const equations = /\\\((.*?)\\\)|\\\[(.*?)\\\]/gs;
let inline = 0;
let display = 0;
for (const file of readdirSync(course).filter(name => name.endsWith('.html'))) {
  const html = readFileSync(new URL(file, course), 'utf8');
  const main = html.split('<main>')[1].split('</main>')[0];
  const prose = main.replace(/<(pre|script|code|samp|svg)\b[^>]*>.*?<\/\1>/gs, '');
  for (const [source, phrase, block] of prose.matchAll(equations)) {
    // The renderer sees a decoded text node. Tags inside delimiters split it.
    assert.ok(!source.includes('<'), file + ' has markup inside ' + source);
    const tex = (phrase ?? block).replaceAll('&lt;', '<').replaceAll('&gt;', '>')
      .replaceAll('&amp;', '&');
    assert.ok(tex.trim(), file + ' has an empty expression');
    try {
      katex.renderToString(tex, {displayMode: block !== undefined, strict: 'error'});
    } catch (error) {
      throw new Error(file + ' ' + source, {cause: error});
    }
    if (block === undefined) inline++;
    else display++;
  }
  assert.doesNotMatch(prose.replace(equations, ''), /\\[()[\]]/, file + ' has unmatched delimiters');
}
assert.ok(inline && display);
console.log('Checked ' + inline + ' inline and ' + display + ' display expressions with offline KaTeX.');
