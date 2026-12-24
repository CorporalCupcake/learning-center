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

// Saturdays 3–8 share the same one-week forecast horizon. Keep the axes fixed
// so that changing the smoothing weight only moves the forecast line.
function plotVisits(chart, actual, predicted) {
  const x = i => 39 + 59 * i;
  const y = value => 162 - (value - 18) * 10;
  const points = values => values.map((v, i) => [x(i), y(v)].join(',')).join(' ');
  const rows = actual.map((v, i) => `Week ${i+3}, actual ${v}, forecast ${predicted[i].toFixed(2)}`);
  chart.setAttribute('aria-label', rows.join('. '));
  chart.innerHTML = `
    <path stroke="currentColor" stroke-width="2.5" d="M8 12h23"/>
    <text x="38" y="16">Actual visits</text>
    <path class="prediction" d="M179 12h24"/>
    <text x="210" y="16">Forecast</text>
    ${[18,21,24,27,30].map(v => `
      <path stroke="currentColor" opacity=".2" d="M32 ${y(v)}h311"/>
      <text text-anchor="end" x="26" y="${y(v)+4}">${v}</text>`).join('')}
    <polyline points="${points(actual)}" fill="none" stroke="currentColor" stroke-width="2.5"/>
    <polyline class="prediction" points="${points(predicted)}"/>
    ${actual.map((v, i) => `
      <circle cx="${x(i)}" cy="${y(v)}" r="3.7"/>
      <rect class="prediction-dot" x="${x(i)-3.5}" y="${y(predicted[i])-3.5}" width="7" height="7"/>
      <text text-anchor="middle" x="${x(i)}" y="185">${i+3}</text>`).join('')}
    <text x="185" y="207" text-anchor="middle">Week</text>`;
}

// Recompute the worked examples from a single changed assumption.
const experiments = {
  spread: ['Pine’s sale price in thousands', 380, 600, 420, 10, price => {
    const sales = [360, 360, 380, price];
    const mean = sales.reduce((sum, x) => sum + x, 0) / sales.length;
    const variance = sales.reduce((sum, x) => sum + (x - mean) ** 2, 0) / sales.length;
    return `Mean ${mean} · Median 370 · Range ${price - 360} · Standard deviation ${Math.sqrt(variance).toFixed(1)}. All amounts are in thousands of dollars.`;
  }],
  'attention-weights': ['Window votes per attic vote', 0, 9, 3, 1, votes => {
    const windowShare = votes / (votes + 1);
    const atticShare = 1 - windowShare;
    return `Attic ${(100 * atticShare).toFixed(1)}% · Window ${(100 * windowShare).toFixed(1)}% · Combined message [${(8 * atticShare).toFixed(2)}, ${(4 * windowShare).toFixed(2)}]`;
  }],
  'forecast-replay': ['Weight on the latest count', 0, 1, 0.5, 0.05, (weight, chart) => {
    const visits = [18, 20, 22, 24, 20, 23, 30, 22];
    let level = visits[0];
    const forecasts = [];
    let early = 0, late = 0;
    for (let i = 1; i < visits.length; i++) {
      if (i >= 2) forecasts.push(level);
      const error = Math.abs(visits[i] - level);
      if (i >= 6) late += error;
      else if (i >= 2) early += error;
      level += weight * (visits[i] - level);
    }
    plotVisits(chart, visits.slice(2), forecasts);
    return `Week 8 forecast ${forecasts.at(-1).toFixed(2)} visits · Actual 22. Average absolute miss in weeks 3–6 was ${(early / 4).toFixed(2)} visits and in weeks 7–8 was ${(late / 2).toFixed(2)}.`;
  }],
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
  let chart;
  if (lab.dataset.experiment === 'forecast-replay') {
    chart = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    chart.setAttribute('viewBox', '0 0 354 214');
    chart.setAttribute('role', 'img');
    chart.classList.add('forecast-chart');
    lab.append(chart);
  }
  function draw() {
    label.textContent = name + ' · ' + input.value;
    result.textContent = calculate(input.valueAsNumber, chart);
  }
  input.addEventListener('input', draw);
  lab.append(label, input, result);
  draw();
  lab.hidden = false;
}
