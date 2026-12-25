(() => {
  const lab = document.getElementById('readout');
  // Each set records the attempts that returned the other digit, starting at 1.
  const mismatches = [
    new Set([8, 29, 47, 55, 91]),
    new Set([4, 10, 17, 22, 24, 35, 42, 56, 62, 65, 68, 79, 81, 94, 96])
  ];
  const grid = lab.querySelector('.log');
  const status = lab.querySelector('output');
  const mark = lab.querySelector('input');

  function showLog() {
    const target = Number(lab.querySelector('[data-target][aria-pressed="true"]').dataset.target);
    const count = Number(lab.querySelector('[data-count][aria-pressed="true"]').dataset.count);
    const cells = document.createDocumentFragment();
    let missed = 0;
    for (let run = 1; run <= count; run++) {
      const mismatch = mismatches[target].has(run);
      const cell = document.createElement('span');
      cell.textContent = mismatch ? 1 - target : target;
      if (mismatch) {
        missed++;
        if (mark.checked) cell.className = 'miss';
      }
      cells.append(cell);
    }
    grid.replaceChildren(cells);
    const summary = missed + (missed === 1 ? ' miss' : ' misses') + ' in ' + count + ' attempts.';
    const prompt = 'Count the ' + (target ? 'zeros' : 'ones') + ' in ' + count + ' attempts.';
    status.textContent = 'Asked for ' + target + '. ' + (mark.checked || count === 100 ? summary : prompt);
  }

  for (const group of lab.querySelectorAll('[role="group"]')) {
    const buttons = group.querySelectorAll('button');
    for (const button of buttons) {
      button.addEventListener('click', () => {
        buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
        showLog();
      });
    }
  }
  mark.addEventListener('change', showLog);
  showLog();
  lab.hidden = false;
})();
