(() => {
  const lab = document.querySelector('.lab');
  const value = id => document.getElementById(id).value;
  const number = id => Number(value(id));
  const calculations = {
    options() {
      const price = number('price');
      const call = value('kind') === 'Call';
      const payoff = Math.max(0, call ? price - 100 : 100 - price);
      const decision = payoff ? 'Exercise' : price === 100 ? 'Either choice pays zero' : 'Let it expire';
      return [
        'Market price SAR ' + price + ' · ' + decision,
        'Payoff SAR ' + payoff + ' − premium SAR 4 = net SAR ' + (payoff - 4),
        'Break-even price SAR ' + (call ? 104 : 96)
      ];
    },
    income() {
      const move = number('shock');
      const loans = number('floating');
      const beta = number('beta');
      const earned = 6 + loans * move / 10000;
      const paid = 2.4 + 80 * beta / 100 * move / 10000;
      return [
        move + ' bp · ' + loans + '% reset · ' + beta + '% beta',
        'In SAR millions, earn ' + earned.toFixed(2) + ' and pay ' + paid.toFixed(2),
        'Annual NII ' + (earned - paid).toFixed(2) + ' · change ' + (earned - paid - 3.6).toFixed(2)
      ];
    },
    repo() {
      const b = value('security') === 'B';
      const need = number('need');
      const haircut = number('haircut');
      const cash = b ? (100 - haircut) / 10 : 9.5;
      return [
        'Need ' + need.toFixed(1) + ' · A haircut 5% · B haircut ' + haircut + '%',
        'Repo capacity ' + cash.toFixed(1) + ' · shortfall ' + Math.max(0, need - cash).toFixed(1),
        b ? 'A remains available for margin.' : 'A is tied up. Tomorrow’s margin call is uncovered.',
        need <= cash && b ? 'Both requirements pass.' : 'Find another source before committing.'
      ];
    },
    stress() {
      const cushion = number('cushion');
      const breaches = [];
      for (let runoff = 0; runoff <= 2; runoff++) {
        for (let rates = 0; rates <= 2; rates++) {
          for (let market = 0; market <= 2; market++) {
            const loss = 4 * runoff + 3 * rates + 2 * market;
            if (loss > cushion) breaches.push({steps: runoff + rates + market, runoff, rates, market, loss});
          }
        }
      }
      const result = ['Cushion ' + cushion + ' · ' + breaches.length + ' of 27 scenarios breach'];
      if (!breaches.length) return [...result, 'Maximum drain is 18. No breach on this grid.'];
      breaches.sort((a, b) => a.steps - b.steps || a.loss - b.loss);
      const best = breaches[0];
      return [...result,
        'Minimum steps ' + best.steps + ' · ' + breaches.filter(b => b.steps === best.steps).length + ' scenarios at this severity',
        'One example in SAR millions',
        'Run-off ' + best.runoff * 4 + ' + margin ' + best.rates * 3 + ' + lost capacity ' + best.market * 2 + ' = ' + best.loss,
        'Below the limit by ' + (best.loss - cushion)
      ];
    }
  };
  function render() {
    lab.querySelector('output').textContent = calculations[lab.id]().join('\n');
  }
  lab.addEventListener('input', render);
  render();
})();
