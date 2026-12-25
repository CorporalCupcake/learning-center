// Ideal resonant two-site model. One tick is a quarter of a full probability cycle.
(() => {
  const lab = document.getElementById('two-dots');
  const buttons = [...lab.querySelectorAll('[data-time]')];
  const output = lab.querySelector('output');
  const history = lab.querySelector('.runs');
  const sites = [...lab.querySelectorAll('.sites span')];
  const totals = [...lab.querySelectorAll('tbody tr')];
  const results = buttons.map(() => [0, 0]);
  let ticks = 1;

  function display(side) {
    sites.forEach((site, i) => site.classList.toggle('occupied', i === (side ?? 0)));
    const [left, right] = results[ticks];
    output.textContent = side === undefined
      ? 'Ready. The electron starts on the left.'
      : 'Last result: ' + (side ? 'right' : 'left') + '. At this setting: ' +
        left + ' left and ' + right + ' right in ' + (left + right) + ' runs.';
    totals[ticks].cells[1].textContent = left;
    totals[ticks].cells[2].textContent = right;
  }

  function select(time) {
    ticks = time;
    buttons.forEach((button, i) => {
      button.setAttribute('aria-pressed', String(time === i));
      totals[i].classList.toggle('current', time === i);
    });
    history.textContent = '';
    display();
  }

  function run(n) {
    const chanceRight = [0, 0.5, 1, 0.5, 0][ticks];
    let side;
    for (let i = 0; i < n; i++) {
      side = Number(Math.random() < chanceRight);
      results[ticks][side]++;
      if (i >= n - 10) history.textContent = (history.textContent + (side ? 'R' : 'L')).slice(-10);
    }
    display(side);
  }
  buttons.forEach(button => button.addEventListener('click', () => select(Number(button.dataset.time))));
  lab.querySelectorAll('[data-runs]').forEach(button =>
    button.addEventListener('click', () => run(Number(button.dataset.runs))));
  lab.querySelector('[data-clear]').addEventListener('click', () => {
    results.forEach(pair => pair.fill(0));
    totals.forEach(row => { row.cells[1].textContent = row.cells[2].textContent = '0'; });
    select(1);
  });
  select(1);
  lab.hidden = false;
})();
