(() => {
  const lab = document.getElementById('readout');
  // Fixed illustrative logs. Positions count from 1, left to right across each row.
  const mismatches = [
    new Set([8, 29, 47, 55, 91]),
    new Set([4, 10, 17, 22, 24, 35, 42, 56, 62, 65, 68, 79, 81, 94, 96])
  ];
  const buttons = [...lab.querySelectorAll('[data-target]')];
  const grid = lab.querySelector('.log');
  const status = lab.querySelector('output');
  const mark = lab.querySelector('input');
  let target = 1;

  function showLog() {
    buttons.forEach(button => button.setAttribute('aria-pressed', String(Number(button.dataset.target) === target)));
    const cells = document.createDocumentFragment();
    let missed = 0;
    for (let run = 1; run <= 100; run++) {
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
    status.textContent = 'Requested ' + target + ' on all 100 runs. ' +
      (100 - missed) + ' matched. ' + missed + ' came back as ' + (1 - target) + '.';
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    target = Number(button.dataset.target);
    showLog();
  }));
  mark.addEventListener('change', showLog);
  showLog();
})();
