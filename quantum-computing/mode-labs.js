// Ideal teaching models. Times in µs, angular frequencies in rad/µs.
// The models use the ground state as 0. None sends jobs to a QPU.
function excitation(omega, delta, duration) {
  const rate = Math.hypot(omega, delta);
  if (!rate) return 0;
  return (omega / rate * Math.sin(rate * duration / 2)) ** 2;
}

// A starts in a definite bit. B gets H, a conditional phase and optionally H.
function phaseReadout(a, angle, mix) {
  const p = mix ? Math.sin(a * angle / 2) ** 2 : 0.5;
  return a ? [0, 0, 1 - p, p] : [1 - p, p, 0, 0];
}

// E = -delta * count + V * (ab + bc + ac/64). Index = 4a + 2b + c.
// Midpoint time steps, split symmetrically: diagonal half, drive, diagonal half.
function sweep(distance, duration, steps = 800) {
  const interaction = 8 * (5 / distance) ** 6;
  const dt = duration / steps;
  const re = new Float64Array(8), im = new Float64Array(8);
  re[0] = 1;
  const states = Array.from({length: 8}, (_, i) => {
    const a = i >> 2, b = (i >> 1) & 1, c = i & 1;
    return {count: a + b + c, penalty: interaction * (a*b + b*c + a*c/64)};
  });
  function halfPhase(delta) {
    for (let i = 0; i < 8; i++) {
      const angle = (states[i].penalty - delta * states[i].count) * dt / 2;
      const cos = Math.cos(angle), sin = Math.sin(angle);
      const r = re[i];
      re[i] = r * cos + im[i] * sin;
      im[i] = im[i] * cos - r * sin;
    }
  }
  for (let k = 0; k < steps; k++) {
    const fraction = (k + 0.5) / steps;
    const delta = -3 + 6 * fraction;
    const omega = 2 * Math.sin(Math.PI * fraction);
    const cos = Math.cos(omega * dt / 2), sin = Math.sin(omega * dt / 2);
    halfPhase(delta);
    // The three X drives commute. Rotate each pair of strings differing at one bit.
    for (const bit of [1, 2, 4]) {
      for (let i = 0; i < 8; i++) {
        if (i & bit) continue;
        const j = i | bit;
        const r = re[i], s = im[i];
        re[i] = cos * r + sin * im[j];
        im[i] = cos * s - sin * re[j];
        re[j] = cos * re[j] + sin * s;
        im[j] = cos * im[j] - sin * r;
      }
    }
    halfPhase(delta);
  }
  return Array.from(re, (r,i) => r*r + im[i]*im[i]);
}

// H on each qubit, diagonal cost phase, then Rx(2 beta) on every wire.
// Each changed bit contributes -i sin(beta), each unchanged bit cos(beta).
function circuit(gamma, beta, middle) {
  const costs = [0, -3, -middle, 5-middle, -3, -6, 5-middle, 10-middle];
  const c = Math.cos(beta), s = Math.sin(beta);
  return costs.map((_, target) => {
    let re = 0, im = 0;
    costs.forEach((cost, source) => {
      const mask = target ^ source;
      const flips = (mask & 1) + ((mask >> 1) & 1) + (mask >> 2);
      const size = (c ** (3-flips)) * (s ** flips) / Math.sqrt(8);
      const angle = -gamma * cost - flips * Math.PI / 2;
      re += size * Math.cos(angle);
      im += size * Math.sin(angle);
    });
    return re*re + im*im;
  });
}

function startModeLab(lab) {
  const get = id => lab.querySelector('#' + id);
  const value = id => Number(get(id).value);
  const percent = x => (100*x).toFixed(2) + '%';
  const result = lab.querySelector('output');
  const bars = lab.querySelector('.mode-bars');
  function showBars(probabilities) {
    const width = Math.log2(probabilities.length);
    if (!bars.childElementCount) {
      probabilities.forEach((_, i) => {
        const line = document.createElement('div');
        const label = document.createElement('code');
        label.textContent = i.toString(2).padStart(width, '0');
        const meter = document.createElement('span');
        meter.append(document.createElement('i'));
        line.append(label, meter, document.createElement('b'));
        bars.append(line);
      });
    }
    probabilities.forEach((p,i) => {
      const row = bars.children[i];
      row.querySelector('i').style.width = (100*p) + '%';
      row.querySelector('b').textContent = percent(p);
    });
  }
  function draw() {
    if (lab.id === 'pulse') {
      const omega = value('strength') * Math.PI, delta = value('offset') * Math.PI;
      const t = value('duration');
      const p = excitation(omega, delta, t);
      const scaleY = t => 156 - 132 * excitation(omega, delta, t);
      get('curve').setAttribute('points', Array.from({length: 401}, (_,i) =>
        (39 + i * 0.75) + ',' + scaleY(i / 200)).join(' '));
      get('reading').setAttribute('cx', 39 + 150*t);
      get('reading').setAttribute('cy', scaleY(t));
      result.textContent = `Ω = ${value('strength')}π, Δ = ${value('offset')}π rad/µs. At ${t.toFixed(2)} µs, P(1) = ${percent(p)}. Expect about ${Math.round(500*p)} ones in 500 shots.`;
    } else if (lab.id === 'sweep') {
      const d = value('spacing'), t = value('time');
      const p = sweep(d, t);
      const invalid = p[3] + p[6] + p[7];
      const v = 8 * (5 / d) ** 6;
      showBars(p);
      result.textContent = `Spacing ${d} µm · Duration ${t} µs\nNeighbour shift ${v.toFixed(3)} rad/µs\nBest valid answer 101: ${percent(p[5])}\nForbidden pairs (011, 110, 111): ${percent(invalid)}\nOther valid answers: ${percent(1 - p[5] - invalid)}`;
    } else if (lab.id === 'circuit') {
      const g = value('gamma'), b = value('beta'), middle = value('reward');
      const p = circuit(g * Math.PI / 32, b * Math.PI / 32, middle);
      const best = middle === 3 ? 5 : 2;
      showBars(p);
      result.textContent = `γ = ${g}π/32 · β = ${b}π/32 · B earns ${middle}\nBest valid answer ${best === 5 ? '101' : '010'}: ${percent(p[best])}\nForbidden pairs (011, 110, 111): ${percent(p[3]+p[6]+p[7])}`;
    } else if (lab.id === 'phase') {
      const a = value('control'), angle = value('angle'), mix = get('mix').checked;
      const p = phaseReadout(a, angle * Math.PI, mix);
      showBars(p);
      result.textContent = `A = ${a} · Interaction angle ${angle}π · Final H ${mix ? 'on' : 'off'}\nP(B = 1) = ${percent(p[1] + p[3])}.`;
    }
  }
  lab.addEventListener('input', draw);
  draw();
}

if (typeof document !== 'undefined') startModeLab(document.querySelector('.lab'));
