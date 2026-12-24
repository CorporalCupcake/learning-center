(() => {
  'use strict';
  const lab = document.querySelector('[data-lab]');
  if (lab) {
    const inputs = [...lab.querySelectorAll('input')];
    const output = lab.querySelector('output');
    const bars = lab.querySelector('.bars');
    const draw = (label, parts) => {
      const line = document.createElement('div');
      const title = document.createElement('b');
      title.textContent = label;
      for (const minutes of parts) {
        const segment = document.createElement('i');
        segment.style.width = 100 * minutes / 160 + '%';
        line.append(segment);
      }
      bars.append(title, line);
    };
    const outcomes = {
      screening: n => (6 - n) + ' unavailable. After excluding one report, ' + (n - 1) +
        ' reports describe ' + (n - 2) + ' distinct studies. Missing reports could change the conclusion.',
      cause: n => 'The estimated additional change is 4 − (' + n + ') = ' + (4 - n) +
        ' cases per hour. ' + (n === 4 ? 'The teams gained equally.' : n > 4 ?
          'The comparison team gained more.' : 'The assisted team gained more.'),
      bias: n => 'Among replies, 9 of ' + n + ' are correct (' + (900 / n).toFixed(1) +
        '%). Across assignments, 9 of 20 are correct (45%). Unanswered cases remaining: ' + (20 - n) + '.',
      measures: n => 'The assisted workflow takes ' + (102 + n) + ' minutes. ' +
        (n === 18 ? 'The two totals tie.' : 'Assistance takes ' + Math.abs(n - 18) +
          (n > 18 ? ' more' : ' fewer') + ' minutes than the template.') + ' Two false confirmations remain.',
      value: (repair, fee) => {
        const net = 2 * (30 - repair) - fee;
        return 'Minutes released: ' + (30 - repair) + '. Net capacity value: SAR ' + net +
          '. ' + (net === 0 ? 'The model breaks even.' : net > 0 ? 'Value exceeds the fee.' :
            'The scenario has negative net value.') + ' Quality still blocks progression.';
      },
      figures: n => {
        bars.replaceChildren();
        draw('Template · 120 min', [120]);
        draw('Assisted · 90 + ' + n + ' min', [90, n]);
        return 'Including ' + n + ' of 32 repair minutes gives ' + (90 + n) +
          ' assisted minutes against 120. ' + (n === 32 ? 'Both recorded repairs are included.' :
            'The comparison omits ' + (32 - n) + ' minutes of recorded work.');
      },
      impact: n => (50 - n) + ' teams are unobserved. Confirmed use is 6 of 50 (12%). ' +
        'If all nonrespondents also used it, the upper bound would be ' + (2 * (56 - n)) + '%.'
    };
    function refresh() {
      for (const input of inputs) input.closest('label').querySelector('b').textContent = input.value;
      output.textContent = outcomes[lab.dataset.lab](...inputs.map(i => Number(i.value)));
    }
    lab.addEventListener('input', refresh);
    lab.querySelector('button').addEventListener('click', () => {
      for (const input of inputs) input.value = input.defaultValue;
      refresh();
    });
    refresh();
    lab.hidden = false;
  }

  const prefix = 'learning-center:research:v1:';
  const note = document.querySelector('.note');
  if (note) {
    const id = prefix + note.dataset.key;
    const entry = note.querySelector('textarea');
    const status = note.querySelector('[role=status]');
    const unavailable = 'Storage unavailable. Copy your work into the offline prompts file.';
    note.querySelector('.editor').hidden = false;
    try {
      entry.value = localStorage.getItem(id) || '';
    } catch { status.textContent = unavailable; }
    entry.addEventListener('input', () => { status.textContent = 'Unsaved changes'; });
    note.querySelector('#save').addEventListener('click', () => {
      try {
        if (entry.value.trim()) localStorage.setItem(id, entry.value);
        else localStorage.removeItem(id);
        status.textContent = entry.value.trim() ? 'Saved in this browser.' : 'Note removed.';
      } catch { status.textContent = unavailable; }
    });
  }

  const desk = document.getElementById('desk');
  if (!desk) return;
  const chapters = [...document.querySelectorAll('.grid section a')];
  const entries = document.getElementById('entries');
  const status = document.getElementById('status');
  const exportButton = document.getElementById('export');
  const clearButton = document.getElementById('clear');
  const keyFor = a => prefix + a.getAttribute('href').replace(/\.html$/, '');
  const unavailable = 'Cannot access this browser’s storage. Use the downloadable prompts offline.';
  function readNotes() {
    return chapters.map(link => ({link, body:localStorage.getItem(keyFor(link)) || ''}));
  }
  function render() {
    desk.hidden = false;
    entries.replaceChildren();
    exportButton.disabled = clearButton.disabled = true;
    try {
      let count = 0;
      for (const {link, body} of readNotes()) {
        link.classList.toggle('saved', !!body);
        if (!body) continue;
        count++;
        const box = document.createElement('details');
        const heading = document.createElement('summary');
        const text = document.createElement('p');
        const edit = document.createElement('a');
        heading.textContent = link.textContent;
        text.textContent = body;
        edit.href = link.href + '#entry';
        edit.textContent = 'Edit in lesson';
        box.append(heading, text, edit);
        entries.append(box);
      }
      status.textContent = count + ' of ' + chapters.length + ' entries saved on this device.';
      exportButton.disabled = clearButton.disabled = !count;
    } catch { status.textContent = unavailable; }
  }
  exportButton.addEventListener('click', () => {
    try {
      const lines = readNotes().filter(row => row.body).map(({link, body}) =>
        '## ' + link.textContent + '\n\n' + body + '\n');
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob(['# Research notebook\n\n', lines.join('\n')], {type:'text/markdown'}));
      a.download = 'research-notebook.md';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    } catch { status.textContent = 'Export unavailable. Copy your entries from this page.'; }
  });
  clearButton.addEventListener('click', () => {
    if (!window.confirm('Remove all research notes in this browser? Export a copy first if you need it.')) return;
    try {
      for (const link of chapters) localStorage.removeItem(keyFor(link));
      render();
    } catch { status.textContent = unavailable; }
  });
  window.addEventListener('pageshow', render);
  window.addEventListener('storage', render);
  render();
})();
