(() => {
  const lab = document.getElementById('first-program');
  const status = lab.querySelector('output');
  for (const button of lab.querySelectorAll('[data-steps]')) {
    const count = Number(button.dataset.steps);
    const row = button.closest('.program');
    button.addEventListener('click', () => {
      const results = [];
      for (let run = 0; run < 10; run++) {
        // Start fresh. Each H acts on both amplitudes before the single read.
        let a = 1, b = 0;
        for (let step = 0; step < count; step++) {
          [a, b] = [(a + b) / Math.SQRT2, (a - b) / Math.SQRT2];
        }
        results.push(Math.random() < b * b ? 1 : 0);
      }
      const ones = results.reduce((sum, bit) => sum + bit, 0);
      row.querySelector('.digits').textContent = results.join(' ');
      row.querySelector('.totals').textContent = (10 - ones) + ' zeros · ' + ones + ' ones';
      status.textContent = button.textContent + ' → ' + results.join(', ') + '. ' +
        (count === 0 ? 'With no H, the starting zero comes straight back.' :
         count === 1 ? 'Try again. Each digit has an independent half chance of being 1.' :
         'The second H undoes the first before you read.');
    });
  }
})();
