(() => {
  const box = document.getElementById('click-box');
  const setting = box.querySelector('select');
  const lamps = box.querySelectorAll('.lamp-row');
  const log = box.querySelector('output');
  const counts = [0, 0];

  function send(n) {
    if (!n) counts.fill(0);
    let last;
    for (let i = 0; i < n; i++) {
      last = setting.value === 'A' || Math.random() < 0.5 ? 0 : 1;
      counts[last]++;
    }
    lamps.forEach((lamp, i) => {
      lamp.classList.toggle('lit', i === last);
      lamp.querySelector('b').textContent = counts[i];
    });
    log.textContent = n
      ? 'Last result • ' + (last ? 'Bottom' : 'Top') + '\n' +
        (counts[0] + counts[1]) + (counts[0] + counts[1] === 1 ? ' press' : ' presses') + '  ·  ' + counts[0] + ' top  ·  ' + counts[1] + ' bottom'
      : 'Ready on ' + setting.value + '. Press once to begin.';
  }
  setting.addEventListener('change', () => send(0));
  for (const button of box.querySelectorAll('[data-send]')) {
    button.addEventListener('click', () => send(Number(button.dataset.send)));
  }
})();
