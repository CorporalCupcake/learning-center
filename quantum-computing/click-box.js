(() => {
  const box = document.getElementById('click-box');
  const stripe = box.querySelector('select');
  const log = box.querySelector('output');
  const counts = [0, 0, 0];
  const labels = ['Stopped at filter', 'Upper click', 'Lower click'];

  function send(n) {
    if (!n) {
      counts.fill(0);
      log.textContent = 'Ready. No photons sent.';
      return;
    }
    let last;
    for (let i = 0; i < n; i++) {
      last = Math.random() < 0.5 ? 0 : Math.random() < Number(stripe.value) ? 1 : 2;
      counts[last]++;
    }
    const [stopped, upper, lower] = counts;
    const passed = upper + lower;
    log.textContent = [
      'Last press • ' + labels[last],
      'Sent ' + (stopped + passed) + '  =  stopped ' + stopped + '  +  passed ' + passed,
      'Passed ' + passed + '  =  upper ' + upper + '  +  lower ' + lower,
      passed ? 'Upper among survivors  ' + upper + '/' + passed + '  (' +
        (100 * upper / passed).toFixed(1) + '%)' : 'No photons have reached the crystal yet.'
    ].join('\n');
  }
  stripe.addEventListener('change', () => send(0));
  for (const button of box.querySelectorAll('[data-send]')) {
    button.addEventListener('click', () => send(Number(button.dataset.send)));
  }
})();
