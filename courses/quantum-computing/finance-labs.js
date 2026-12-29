(() => {
  const lab = document.querySelector('.lab');
  const get = id => document.getElementById(id);
  const number = id => Number(get(id).value);
  const sites = [];
  if (lab.id === 'atoms') {
    for (let i = 0; i < 20; i++) {
      const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      circle.setAttribute('cx', 52 + 24 * (i % 10));
      circle.setAttribute('cy', 183 + 24 * Math.floor(i / 10));
      circle.setAttribute('r', 7);
      circle.setAttribute('stroke', 'var(--accent)');
      get('traps').append(circle);
      sites.push(circle);
    }
  }
  const calculations = {
    sequence() {
      const amounts = {AB: 8, BC: 7, CA: 6};
      const net = {A: 0, B: 0, C: 0};
      const need = {A: 0, B: 0, C: 0};
      const steps = [];
      for (const key of get('order').value.split(' ')) {
        const [from, to] = key;
        net[from] -= amounts[key];
        net[to] += amounts[key];
        need[from] = Math.max(need[from], -net[from]);
        steps.push(key + ' · ' + [net.A, net.B, net.C].join(' / '));
      }
      return ['Cumulative flows for A / B / C', ...steps,
        'Opening cash ' + [need.A, need.B, need.C].join(' / '),
        'Total ' + (need.A + need.B + need.C) + ' million'];
    },
    success() {
      const p = number('probability') / 100;
      if (!p) return ['0% success · No finite shot count meets the target.'];
      const shots = Math.ceil(Math.log(0.01) / Math.log1p(-p));
      return [
        number('probability') + '% per shot · ' + shots + ' shots · ' + Math.ceil(shots / 500) + ' job(s)',
        'Sampling time ' + (shots / number('rate')).toFixed(3) + ' seconds'
      ];
    },
    atoms() {
      const d = number('distance');
      const n = number('occupied');
      get('atom').setAttribute('cx', 160 + d);
      sites.forEach((circle, i) => circle.setAttribute('fill', i < n ? 'var(--accent)' : 'none'));
      return [
        d + ' µm · ' + (d < 5 ? 'Too close' : d > 70 ? 'Outside radius' : 'Both distances pass'),
        'Interaction relative to 5 µm ≈ ' + ((5 / d) ** 6).toPrecision(4) + '×',
        n + ' of 20 sites filled (' + 5 * n + '%) · ' + (n <= 9 ? 'Within filling limit' : 'Above filling limit')
      ];
    },
    accuracy() {
      const k = number('factor');
      return [
        'Target error divided by ' + k,
        'Independent Monte Carlo draws × ' + k * k,
        'Ideal coherent calls × ' + k,
        'Measure time per draw and per call before comparing speed.'
      ];
    }
  };
  function render() {
    lab.querySelector('output').textContent = calculations[lab.id]().join('\n');
  }
  lab.addEventListener('input', render);
  render();
})();
