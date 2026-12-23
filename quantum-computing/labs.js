'use strict';

const lab = document.querySelector('.lab');
const pi = Math.PI;
const format = value => value.toFixed(4);
const output = document.createElement('output');
output.setAttribute('aria-live', 'polite');

function slider(name, min, max, step, initial) {
  const label = document.createElement('label');
  const input = document.createElement('input');
  const value = document.createElement('span');
  Object.assign(input, {type: 'range', min, max, step, value: initial});
  value.textContent = input.value;
  input.oninput = () => { value.textContent = input.value; };
  label.append(name, input, value);
  lab.append(label);
  return () => input.valueAsNumber;
}

function phaseLab() {
  lab.append('Prepare Ry(θ)|0⟩ and rotate about Z by φ. Try θ = 0.5π and sweep φ from 0 to π. Compare the X and Z measurements.');
  const theta = slider('θ in multiples of π', 0, 1, 0.01, 0.5);
  const phi = slider('φ in multiples of π', 0, 2, 0.01, 0);
  return () => {
    const x = Math.sin(theta()*pi)*Math.cos(phi()*pi);
    const y = Math.sin(theta()*pi)*Math.sin(phi()*pi);
    const z = Math.cos(theta()*pi);
    return [
      'Bloch vector  (' + [x,y,z].map(format).join(', ') + ')',
      'P(0) in Z     ' + format((1+z)/2),
      'P(+) in X     ' + format((1+x)/2),
      'P(+i) in Y    ' + format((1+y)/2)
    ].join('\n');
  };
}

function circuitLab() {
  let state = [1,0,0,0];
  let history = [];
  const scale = Math.SQRT1_2;
  const gates = {
    'H left': ([a,b,c,d]) => [a+c,b+d,a-c,b-d].map(x => x*scale),
    'H right': ([a,b,c,d]) => [a+b,a-b,c+d,c-d].map(x => x*scale),
    'X left': ([a,b,c,d]) => [c,d,a,b],
    'Z left': ([a,b,c,d]) => [a,b,-c,-d],
    'CNOT': ([a,b,c,d]) => [a,b,d,c],
    'Reset': () => [1,0,0,0]
  };
  const render = () => {
    const rows = state.map((a,i) => i.toString(2).padStart(2,'0') + '      ' +
      format(a).padStart(7) + '      ' + format(a*a));
    return ['00 → ' + (history.join(' → ') || 'ready'), 'Bits    Amplitude    Probability', ...rows].join('\n');
  };
  for (const [name, gate] of Object.entries(gates)) {
    const button = document.createElement('button');
    button.textContent = name;
    button.onclick = () => {
      state = gate(state);
      if (name === 'Reset') history = [];
      else history.push(name);
      output.textContent = render();
    };
    lab.append(button);
  }
  return render;
}

function simulationLab() {
  lab.append('Start at the north pole. Compare alternating Z and X rotations with exact motion around the combined axis for H = (X + Z)/2.');
  const time = slider('Time', 0, 6, 0.1, 2);
  const slices = slider('Slices', 1, 64, 1, 2);
  return () => {
    const angle = time()/slices();
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    let x = 0, y = 0, z = 1;
    for (let i=0; i<slices(); i++) {
      [x,y] = [c*x-s*y, s*x+c*y];
      [y,z] = [c*y-s*z, s*y+c*z];
    }
    const full = Math.SQRT2*time();
    const exact = [(1-Math.cos(full))/2, -Math.sin(full)/Math.SQRT2, (1+Math.cos(full))/2];
    const estimate = [x,y,z];
    const distance = Math.hypot(...estimate.map((v,i) => v-exact[i]));
    return 'Exact    ' + exact.map(format).join('  ') + '\nSliced   ' +
      estimate.map(format).join('  ') + '\nVector distance   ' + format(distance);
  };
}

function readoutLab() {
  lab.append('Increase a and b toward 0.5. Watch the multiplier for uncertainty in the observed fraction.');
  const a = slider('False one rate a',0,0.5,0.01,0.05);
  const b = slider('False zero rate b',0,0.5,0.01,0.15);
  const q = slider('Observed fraction q',0,1,0.01,0.45);
  return () => {
    const contrast = 1-a()-b();
    if (contrast === 0) return 'No information about p remains. Both inputs give identical readout statistics.';
    const p = (q()-a())/contrast;
    return 'Estimated p   ' + format(p) + '\nUncertainty multiplier   ' + format(1/contrast) +
      (p < -1e-12 || p > 1+1e-12 ? '\nOutside the physical range. Check counting uncertainty and calibration.' : '');
  };
}

function probability(x,w) {
  return Math.sin((x+w)/2)**2;
}

function responseLab() {
  lab.append('The same weight applies to every input. Move it and compare the two endpoint predictions.');
  const x = slider('Input x / π',0,2,0.01,0);
  const w = slider('Weight w / π',0,2,0.01,0.5);
  return () => {
    const first = probability(0,w()*pi);
    const second = probability(pi,w()*pi);
    return 'P(1 | x)   ' + format(probability(x()*pi,w()*pi)) +
      '\nEndpoints  ' + [first,second].map(format).join(', ') +
      '\nMean squared loss   ' + format((first**2+(1-second)**2)/2);
  };
}

function capstoneLab() {
  const data = Array.from({length:24}, (_,j) => {
    const x = 2*pi*j/24;
    return {x, y:Number(Math.cos(x+pi/4) < -1e-12)};
  });
  const train = data.filter((_,j) => j%2 === 0);
  const test = data.filter((_,j) => j%2 === 1);
  const loss = (rows,predict) => rows.reduce((sum,row) =>
    sum + (predict(row.x)-row.y)**2, 0)/rows.length;
  let best = Infinity;
  let weight;
  for (let k=0; k<24; k++) {
    const angle = 2*pi*k/24;
    const score = loss(train,x => probability(x,angle));
    if (score < best-1e-12) {
      weight = angle;
      best = score;
    }
  }
  const shots = slider('Shots per test point (2 to this power)',5,9,1,5);
  const seed = slider('Trial seed',1,5,1,1);
  return () => {
    const count = 2**shots();
    let state = seed();
    function sample(p) {
      let ones = 0;
      for (let i=0;i<count;i++) {
        state = (Math.imul(1664525,state)+1013904223) >>> 0;
        if (state/4294967296 < p) ones++;
      }
      return ones/count;
    }
    const exact = test.map(row => probability(row.x,weight));
    const sampled = exact.map(sample);
    const score = values => {
      const mse = values.reduce((sum,p,j) => sum+(p-test[j].y)**2,0)/test.length;
      const errors = values.filter((p,j) => Number(p>0.5+1e-12)!==test[j].y).length;
      return format(mse)+'     '+errors;
    };
    return [
      'Frozen w / π = '+format(weight/pi)+'    Training loss '+format(best),
      'Shots per point '+count+'    Total test shots '+count*test.length,
      'Predictor       MSE        Errors / 12',
      'Prevalence      '+score(test.map(() => 0.5)),
      'Classical       '+score(test.map(row => (1-Math.cos(row.x+weight))/2)),
      'Exact circuit   '+score(exact),
      'Sampled         '+score(sampled),
      'Boundary estimates (j = 3, 15)   '+[sampled[1],sampled[7]].map(format).join(', '),
      'Class 1 requires p > 0.5. Training uses exact probabilities.'
    ].join('\n');
  };
}

function positionLab() {
  lab.append('Keep the interval ending at 2 meters. Try a spread of 4 meters and then 8. Predict the interval probability before moving the slider.');
  const spread = slider('Spread in meters from 0', 1, 10, 1, 4);
  const end = slider('Interval end in meters from 0', 0, 10, 1, 2);
  const chart = document.createElement('div');
  chart.className = 'density-chart';
  chart.setAttribute('aria-hidden', 'true');
  const plot = document.createElement('div');
  plot.className = 'density-plot';
  const densityBar = document.createElement('div');
  densityBar.className = 'density-bar';
  const shadedArea = document.createElement('div');
  shadedArea.className = 'density-area';
  densityBar.append(shadedArea);
  plot.append(densityBar);
  const caption = document.createElement('p');
  caption.textContent = 'Position from 0 to 10 meters. The shaded area shows the probability in the selected interval.';
  chart.append(plot, caption);
  lab.append(chart);
  return () => {
    const width = spread();
    const density = 1 / width;
    const overlap = Math.min(end(), width);
    densityBar.style.width = width * 10 + '%';
    densityBar.style.height = density * 100 + '%';
    shadedArea.style.width = overlap / width * 100 + '%';
    return [
      'Density inside the spread: ' + format(density) + ' per meter',
      'Interval inside the spread: ' + overlap + ' meters',
      'Probability in the interval: ' + format(overlap * density)
    ].join('\n');
  };
}

function bellLab() {
  lab.append('Mix the Bell pair with a source that gives independent fair outcomes at both stations in every basis. Compare a Bell fraction of 1 with 0.7 and 0.');
  const fraction = slider('Fraction of Bell pairs', 0, 1, 0.01, 1);
  return () => {
    const correlation = fraction() / Math.SQRT2;
    const score = 4 * correlation;
    return [
      'E(A₀,B₀), E(A₀,B₁), E(A₁,B₀): ' + format(correlation),
      'E(A₁,B₁): ' + format(-correlation),
      'CHSH score S: ' + format(score),
      'Local bound: 2 · ' + (score > 2 ? 'Prediction exceeds the bound' : 'Prediction is within the bound')
    ].join('\n');
  };
}

const experiments = [phaseLab,circuitLab,simulationLab,readoutLab,responseLab,capstoneLab,positionLab,bellLab];
const calculate = experiments[Number(lab.dataset.unit)-1]();
lab.append(output);
lab.oninput = () => { output.textContent = calculate(); };
output.textContent = calculate();
