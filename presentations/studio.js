(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const quiz = document.querySelector('.quiz');
  if (quiz) {
    quiz.querySelector('.choices').hidden = false;
    for (const button of quiz.querySelectorAll('button')) {
      button.addEventListener('click', () => {
        const right = button.dataset.answer === '1';
        for (const b of quiz.querySelectorAll('button')) b.setAttribute('aria-pressed', b === button);
        quiz.querySelector('[role=status]').textContent = right ?
          'Your choice fits the situation. Here’s why.' :
          'Which constraint would your choice miss? Compare the two approaches below.';
        quiz.querySelector('details').open = true;
      });
    }
  }

  const lab = document.querySelector('.lab');
  if (lab) {
    const out = lab.querySelector('output');
    const controls = [...lab.querySelectorAll('input,select')];
    const cards = ['Request two analyst-days','Explain the missing receipt','Show initial effort','Count repairs','Compare options','Confirm the decision'];
    let order = [2,4,1,0,5,3];
    function arrange(focusIndex, action) {
      const list = byId('cards');
      list.replaceChildren();
      for (const [i, id] of order.entries()) {
        const li = document.createElement('li');
        li.textContent = cards[id] + ' ';
        for (const step of [-1,1]) {
          const b = document.createElement('button');
          b.textContent = step < 0 ? '↑' : '↓';
          b.setAttribute('aria-label', 'Move ' + cards[id] + (step < 0 ? ' up' : ' down'));
          const target = i + step;
          b.disabled = target < 0 || target >= order.length;
          b.onclick = () => {
            [order[i], order[target]] = [order[target], order[i]];
            arrange(target,step);
          };
          li.append(b);
        }
        list.append(li);
      }
      if (focusIndex !== undefined) {
        const buttons = list.children[focusIndex].querySelectorAll('button');
        const target = buttons[action === -1 ? 0 : 1];
        (target.disabled ? [...buttons].find(b => !b.disabled) : target).focus();
      }
      const wrong = order.findIndex((id,i) => id !== i);
      out.textContent = wrong < 0 ? 'All six cards match. Try reading only the headings aloud.' :
        'At position ' + (wrong+1) + ', try “' + cards[wrong] + '”.';
    }
    const activities = {
      contract(slot, discussion) {
        const left = slot * 60 - discussion * 60 - 45;
        return left > 0 ? left + ' seconds left for remarks. ' +
          (left >= 135 ? 'The 135-second version fits.' : 'Use a shorter route or renegotiate the slot.') :
          'No time for prepared remarks. Reduce discussion or ask for a longer slot.';
      },
      hierarchy(layout) {
        byId('draft').hidden = layout !== 0;
        lab.querySelector('.frame').hidden = layout !== 1;
        return ['Where do your eyes land first?', 'Find the extra work and the decision it changes.',
          'What was compared? Which total was higher and what did the data represent?'][layout];
      },
      scale(start) {
        lab.querySelectorAll('.compare i').forEach((bar, i) => {
          bar.style.width = 100 * (120 + 2*i - start) / (122 - start) + '%';
        });
        return 'The lower bar looks ' + ((122-start)/(120-start)).toFixed(2) +
          ' times as long. The actual total is only 1.7% higher. ' +
          (start ? 'Return to zero for an honest length comparison.' : 'Both lengths represent total effort.');
      },
      voice(words, pace, pauses) {
        const seconds = 60 * words / pace + pauses;
        return 'Estimated duration ' + seconds.toFixed(1) + ' seconds. ' +
          (seconds > 60 ? 'Cut at least ' + (words - Math.floor((60-pauses)*pace/60)) + ' words at this pace.' :
            'Fits the minute on paper. Try it aloud with the pauses.');
      },
      demo(record, reply) {
        const correct = [1,0,2][record];
        return (correct === reply ? 'Supported. ' : 'Try another reply. ') +
          ['Dispatch alone leaves receipt unknown.', 'Credit has been verified. Give the customer that information.',
            'The payment was returned. State that outcome explicitly.'][record];
      },
      challenge(repair) {
        return (102+repair) + ' assisted minutes. ' + (repair === 18 ? 'A tie.' :
          Math.abs(18-repair) + (repair > 18 ? ' more' : ' fewer') + ' than templates.') +
          (repair === 20 ? ' Recorded example.' : ' Hypothetical timing.') + ' Both false assurances remain.';
      },
      final(...scores) {
        const scope = scores.pop();
        const total = scores.reduce((sum,n) => sum+n,0);
        const min = Math.min(...scores);
        const weak = ['purpose','reasoning','design','delivery','follow-through'].filter((_,i)=>scores[i]===min);
        return total + '/10. ' + (!scope ? 'Make the synthetic setting clear before the next run.' :
          min === 2 ? 'Try the shorter version with a new listener.' : 'Practise ' + weak.join(', ') + ' again.');
      }
    };
    function update() {
      const values = controls.map(c => {
        if (c.tagName === 'SELECT') return c.selectedIndex;
        if (c.type === 'checkbox') return c.checked;
        c.closest('label').querySelector('b').textContent = c.value;
        return Number(c.value);
      });
      if (byId('cards')) arrange();
      else out.textContent = activities[lab.dataset.lab](...values);
    }
    lab.addEventListener('input', update);
    lab.querySelector('.reset').onclick = () => {
      for (const c of controls) {
        if (c.tagName === 'SELECT') c.selectedIndex = 0;
        else if (c.type === 'checkbox') c.checked = false;
        else c.value = c.defaultValue;
      }
      order = [2,4,1,0,5,3];
      update();
    };
    lab.hidden = false;
    update();
  }

  const prefix = 'learning-center:presentations:v1:';
  const note = document.querySelector('.note');
  if (note) {
    const key = prefix + note.dataset.key;
    const field = byId('entry');
    const status = note.querySelector('[role=status]');
    const error = 'Storage unavailable. Copy your work into the offline workbook.';
    byId('editor').hidden = false;
    try { field.value = localStorage.getItem(key) || ''; } catch { status.textContent = error; }
    field.oninput = () => { status.textContent = 'Unsaved changes'; };
    byId('save').onclick = () => {
      try {
        if (field.value.trim()) localStorage.setItem(key, field.value);
        else localStorage.removeItem(key);
        status.textContent = field.value.trim() ? 'Saved in this browser.' : 'Note removed.';
      } catch { status.textContent = error; }
    };
  }
  const notebook = byId('notebook');
  if (notebook) {
    const links = [...document.querySelectorAll('.grid section a')];
    const status = notebook.querySelector('[role=status]');
    const key = a => prefix + a.getAttribute('href').replace(/\.html$/, '');
    function refresh() {
      notebook.hidden = false;
      const notes = [];
      byId('entries').replaceChildren();
      byId('clear').disabled = byId('export').disabled = true;
      try {
        for (const link of links) {
          const text = localStorage.getItem(key(link));
          link.classList.toggle('saved', !!text);
          if (!text) continue;
          const heading = link.textContent.replace(/^(\d+)/, '$1. ');
          notes.push('## ' + heading + '\n\n' + text);
          const item = document.createElement('details');
          const title = document.createElement('summary');
          title.textContent = heading;
          const note = document.createElement('p');
          note.dir = 'auto';
          note.textContent = text;
          const edit = document.createElement('a');
          edit.href = link.href + '#entry';
          edit.textContent = 'Edit in lesson';
          item.append(title, note, edit);
          byId('entries').append(item);
        }
        status.textContent = notes.length + ' of ' + links.length + ' practice notes saved.';
        byId('clear').disabled = byId('export').disabled = !notes.length;
        byId('export').onclick = () => {
          const a = document.createElement('a');
          a.href = URL.createObjectURL(new Blob(['# My presentation\n\n', notes.join('\n\n')], {type:'text/markdown'}));
          a.download = 'presentation-notes.md';
          a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 1000);
        };
      } catch { status.textContent = 'Storage unavailable. Use the downloadable workbook.'; }
    }
    byId('clear').onclick = () => {
      if (!confirm('Remove all saved presentation notes from this browser? Export first to keep a copy.')) return;
      for (const link of links) localStorage.removeItem(key(link));
      refresh();
    };
    window.addEventListener('pageshow', refresh);
    window.addEventListener('storage', refresh);
    refresh();
  }

  if (!byId('stage')) return;
  const sheets = [...document.querySelectorAll('.sheet')];
  let current, route, elapsed, started, interval;
  const slot = byId('slot');
  function show(n) {
    current = n;
    sheets.forEach((s,i) => { s.hidden = i+1 !== current; });
    byId('position').textContent = 'Slide ' + n + (n > 6 ? ' · Backup exhibit' : ' · Route ' + route.join(' → '));
    byId('jump').value = String(n);
    byId('prev').disabled = !route.some(k=>k<n);
    byId('next').disabled = !route.some(k=>k>n);
  }
  function tick() {
    const time = elapsed + (interval ? performance.now() - started : 0);
    const seconds = Number(slot.value) - Math.floor(time/1000);
    const n = Math.abs(seconds);
    byId('remaining').textContent = (seconds < 0 ? 'Over by ' : '') +
      Math.floor(n/60) + ':' + String(n%60).padStart(2,'0');
  }
  function reset() {
    clearInterval(interval);
    elapsed = interval = 0;
    byId('start').textContent = 'Start timer';
    route = {300:[1,2,3,4,5,6],120:[1,4,6],30:[6]}[slot.value];
    byId('response').hidden = true;
    byId('question').textContent = '';
    for (const s of sheets) s.querySelector('details').open = false;
    show(route[0]);
    tick();
  }
  byId('start').onclick = () => {
    if (interval) {
      elapsed += performance.now()-started;
      clearInterval(interval);
      interval = 0;
      byId('start').textContent = 'Resume';
    } else {
      started = performance.now();
      interval = setInterval(tick, 200);
      byId('start').textContent = 'Pause';
    }
    tick();
  };
  byId('reset').onclick = slot.onchange = reset;
  byId('prev').onclick = () => show(route.filter(k=>k<current).pop());
  byId('next').onclick = () => show(route.find(k=>k>current));
  byId('back').onclick = () => show(6);
  byId('jump').onchange = ev => show(Number(ev.target.value));
  document.addEventListener('keydown', ev => {
    if (ev.altKey || ev.ctrlKey || ev.metaKey || ev.target.closest('select,input,textarea')) return;
    if (ev.key === 'ArrowLeft') byId('prev').click();
    if (ev.key === 'ArrowRight') byId('next').click();
  });
  const questions = [
    ['How many staff posts could we remove?', 'We cannot infer staffing from synthetic effort. Finance would need actual demand, shift and cost data.'],
    ['Where did the 32 minutes come from?', 'Open backup A. The two repairs took 12 and 20 minutes. Return to the decision.'],
    ['What if the second repair took only two minutes?', 'Backup B shows 104 minutes. That reverses the time comparison. The two incorrect replies still block release.'],
    ['Can we use this for one customer tomorrow?', 'No. This request covers offline testing with synthetic cases only.'],
    ['Why fund another test?', 'We can test a specific wording change on fresh cases. If those are unavailable, keep the templates and release the two days.'],
    ['What percentage of live replies would fail?', 'We do not know. Two of twelve is an exercise count. Offer a date to return with a proposal for representative evaluation.'],
    ['You have ten seconds. What do you want?', 'Please approve two analyst-days for an offline retest. Customer messaging stays unchanged.']
  ];
  let previous = -1;
  byId('draw').onclick = () => {
    const i = (previous + 1 + Math.floor(Math.random()*(questions.length - (previous<0 ? 0 : 1)))) % questions.length;
    previous = i;
    byId('question').textContent = questions[i][0];
    byId('response').querySelector('p').textContent = questions[i][1];
    byId('response').open = byId('response').hidden = false;
  };
  for (const id of ['clock','move','interrupt']) byId(id).hidden = false;
  reset();
})();
