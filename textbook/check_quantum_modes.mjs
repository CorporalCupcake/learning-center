// Run with node textbook/check_quantum_modes.mjs. These are ideal model tests.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const models = {};
runInNewContext(readFileSync(new URL('../courses/quantum-computing/mode-labs.js', import.meta.url), 'utf8'), models);
const {excitation, sweep, circuit, phaseReadout} = models;
const pi = Math.PI;
function close(x, y, tolerance = 1e-10) {
  assert.ok(Math.abs(x - y) < tolerance, `${x} differs from ${y}`);
}
function distribution(p) {
  assert.ok(p.every(x => x >= 0 && x <= 1 + 1e-10));
  close(p.reduce((a, b) => a+b, 0), 1);
}
close(excitation(0,0,1), 0);
close(excitation(pi,0,0.5), 0.5);
close(excitation(pi,0,1), 1);
close(excitation(pi,0,2), 0);
close(excitation(pi,pi,1 / Math.sqrt(2)), 0.5);
for (const a of [0,1]) {
  for (const mix of [false,true]) {
    for (let i = 0; i <= 40; i++) {
      const angle = pi*i/20;
      const p = phaseReadout(a, angle, mix);
      distribution(p);
      close(p[2]+p[3], a);
      close(p[1]+p[3], mix ? (1 - Math.cos(a*angle))/2 : 0.5);
    }
  }
}

// Independent reference values from fourth-order Runge–Kutta integration
// of the 8 coupled amplitude equations, with 1,600 steps per sweep.
for (const [distance, time, expected] of [
  [5,0,1], [5,2,0.56326], [5,3,0.55229], [5,6,0.86062], [10,6,0.98196]
]) {
  const p = sweep(distance,time);
  distribution(p);
  close(p[1],p[4]);
  close(p[3],p[6]);
  close(p[time === 0 ? 0 : distance === 5 ? 5 : 7], expected, 0.00001);
  const finer = sweep(distance,time,1600);
  p.forEach((v,i) => close(v,finer[i],0.00001));
}

for (const reward of [3,7]) {
  for (let g=0; g<=32; g++) {
    for (let b=0; b<=16; b++) {
      const p = circuit(pi*g/32, pi*b/32, reward);
      distribution(p);
      if (!g || !b) p.forEach(x=>close(x,1/8));
      close(p[1],p[4]);
      close(p[3],p[6]);
    }
  }
}
close(circuit(pi/8,3*pi/8,3)[5], 0.31574, 0.00001);
close(circuit(9*pi/32,pi/4,7)[2], 0.65289, 0.00001);
console.log('Verified single-atom pulses, three-atom sweeps, digital circuits and mixed readout.');
