// Normal lessons and the interactive pages use the same completion keys.
const lessonButton = document.querySelector('article .done-btn');
if (lessonButton) {
  const file = location.pathname.split('/').pop();
  const progress = window.PROGRESS;
  progress.visit(file);
  function paintProgress() {
    const done = progress.done(file);
    lessonButton.hidden = false;
    lessonButton.setAttribute('aria-pressed', String(done));
    lessonButton.textContent = done ? '✓ Done · undo' : 'Mark this lesson as done';
  }
  lessonButton.addEventListener('click', () => {
    progress.setDone(file, !progress.done(file));
    paintProgress();
  });
  window.addEventListener('pageshow', paintProgress);
  paintProgress();

  // Save a stable section anchor instead of a pixel position on long chapters.
  const headings = [...document.querySelectorAll('article > h2[id], article > .method[id]')];
  if (headings.length > 4) {
    let scheduled = false;
    let current = '';
    function rememberSection() {
      scheduled = false;
      const active = headings.findLast(h => h.getBoundingClientRect().top <= innerHeight / 3);
      const anchor = active ? '#' + active.id : '';
      if (anchor !== current) {
        current = anchor;
        progress.visit(file, anchor);
        for (const link of document.querySelectorAll('.section-rail a')) {
          if (link.hash === current) link.setAttribute('aria-current', 'location');
          else link.removeAttribute('aria-current');
        }
      }
    }
    window.addEventListener('scroll', () => {
      if (!scheduled) requestAnimationFrame(rememberSection);
      scheduled = true;
    }, {passive: true});
    window.addEventListener('pageshow', rememberSection);
  }
}

// A search result or saved place should open the relevant notes, even on a fresh load.
function revealTopic() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target) return;
  const notes = target.matches('.method') ? target.querySelector('details') : target.closest('details');
  if (notes) notes.open = true;
  const outer = target.closest('.application');
  if (outer?.tagName === 'DETAILS') outer.open = true;
}
revealTopic();
window.addEventListener('hashchange', revealTopic);

// Recompute the worked examples from a single changed assumption.
const experiments = {
  learn: ['Call when the gap reaches this many thousands', 0, 50, 20, 1, cutoff => {
    const data = [[5,false],[15,false],[25,true],[45,true]];
    const calls = data.filter(([gap]) => gap >= cutoff);
    const wrong = data.filter(([gap, error]) => (gap >= cutoff) !== error);
    return `${calls.length} call${calls.length === 1 ? '' : 's'} · ${wrong.length} mistake${wrong.length === 1 ? '' : 's'} on the four past homes. On the new listings, ${cutoff <= 20 ? 'both Oak and Pine qualify' : 'only Oak qualifies'}.`;
  }],
  'base-rates': ['Real errors among 1,000 homes', 0, 1000, 10, 10, count => {
    const caught = count * 9 / 10, falseAlarms = (1000 - count) / 10;
    return `${caught} genuine flags and ${falseAlarms} false alarms. ${(100*caught/(caught+falseAlarms)).toFixed(1)}% of the flags are genuine.`;
  }],
  audit: ['Daily calls', 1, 6, 2, 1, count => {
    // The held-out truth in the table, ordered by each model's score.
    const caughtA = [1,0,1,0,0,0].slice(0,count).reduce((a,b) => a+b, 0);
    const caughtB = Math.min(2,count);
    const value = hits => hits * 40 - count * 5;
    return `A finds ${caughtA} of 2 errors, net value ${value(caughtA)}. B finds ${caughtB} of 2, net value ${value(caughtB)}. ${caughtA === caughtB ? 'They tie at this capacity.' : 'B earns more at this capacity.'}`;
  }],
  review: ['Issues found in the random sample of 330', 0, 12, 2, 1, count => {
    const missed = count * 30;
    return `Estimated misses outside the queue: ${missed}. Estimated recall: ${(2000/(20+missed)).toFixed(1)}%. ${count === 0 ? 'Zero observed misses still leaves uncertainty.' : 'This assumes a representative sample.'}`;
  }]
};
const lab = document.querySelector('[data-experiment]');
if (lab) {
  const [name, min, max, value, step, calculate] = experiments[lab.dataset.experiment];
  const input = document.createElement('input');
  Object.assign(input, {type: 'range', min, max, step, value, id: 'setting'});
  const label = document.createElement('label');
  label.htmlFor = input.id;
  const result = document.createElement('output');
  result.setAttribute('for', input.id);
  function draw() {
    label.textContent = name + ' · ' + input.value;
    result.textContent = calculate(input.valueAsNumber);
  }
  input.addEventListener('input', draw);
  lab.append(label, input, result);
  draw();
  lab.hidden = false;
}
