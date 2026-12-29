'use strict';

const lab = document.querySelector('[data-lab]');
const result = document.createElement('output');
result.setAttribute('aria-live', 'polite');

function instructions(text) {
  const paragraph = document.createElement('p');
  paragraph.textContent = text;
  lab.append(paragraph);
}

function field(...contents) {
  const label = document.createElement('label');
  label.append(...contents);
  lab.append(label);
}

function slider(text, min, max, initial) {
  const input = document.createElement('input');
  Object.assign(input, { type: 'range', min, max, step: 1, value: initial });
  const value = document.createElement('span');
  field(text, input, value);
  return () => {
    value.textContent = input.value;
    return input.valueAsNumber;
  };
}

function checkbox(text, initial = false) {
  const input = document.createElement('input');
  Object.assign(input, { type: 'checkbox', checked: initial });
  field(input, text);
  return () => input.checked;
}

function schedule() {
  instructions('Requirements take two working days, testing takes two, and the gate review takes one. Try delaying the screens by two days. Then assign both builds to one engineer.');
  const feed = slider('Status feed build (days)', 1, 12, 4);
  const screens = slider('Tracker screens build (days)', 1, 12, 3);
  const sharedEngineer = checkbox('One engineer builds both, starting with the feed');
  return () => {
    const feedDays = feed();
    const screenDays = screens();
    if (sharedEngineer()) {
      return [
        'Earliest finish: day ' + (5 + feedDays + screenDays),
        'Critical sequence: requirements → feed → screens → tests → gate',
        'Each build has zero float in this sequence.'
      ];
    }
    const longestBuild = Math.max(feedDays, screenDays);
    const criticalBuild = feedDays === screenDays ? 'Both builds' :
      feedDays > screenDays ? 'Status feed' : 'Tracker screens';
    return [
      'Earliest finish: day ' + (5 + longestBuild),
      'Critical build: ' + criticalBuild,
      'Status feed float (days): ' + (longestBuild - feedDays),
      'Tracker screens float (days): ' + (longestBuild - screenDays)
    ];
  };
}

function cost() {
  instructions('Planned value on the reporting date is SAR 60,000. Change the earned value or actual cost to see which conclusions move.');
  const earned = slider('Earned value (SAR thousands)', 0, 120, 48);
  const actual = slider('Actual cost (SAR thousands)', 0, 160, 55);
  function amount(value) {
    return (value < 0 ? '−SAR ' : 'SAR ') + (Math.abs(value) * 1000).toLocaleString('en-US');
  }
  return () => {
    const ev = earned();
    const ac = actual();
    const scheduleVariance = ev - 60;
    const costVariance = ev - ac;
    return [
      'Schedule variance (EV − PV): ' + amount(scheduleVariance),
      'Cost variance (EV − AC): ' + amount(costVariance),
      'Schedule performance index (EV/PV): ' + (ev / 60).toFixed(2),
      'Cost performance index (EV/AC): ' + (ac ? (ev / ac).toFixed(2) : 'undefined at zero actual cost')
    ];
  };
}

function release() {
  instructions('Check an item when its evidence is recorded. This fictional pilot requires all three. Start with Friday’s evidence for version 3.');
  const tests = checkbox('Mandatory tests and business acceptance complete');
  const approval = checkbox('Required control approvals recorded');
  const fallback = checkbox('Operations has rehearsed the fallback', true);
  return () => {
    const missing = [];
    if (!tests()) missing.push('Product: complete tests and record business acceptance.');
    if (!approval()) missing.push('Controls: record the required approvals.');
    if (!fallback()) missing.push('Operations: rehearse and record the fallback.');
    return missing.length
      ? ['Hold the launch.', ...missing]
      : ['Ready for the release authority to decide.', 'Record the decision, pilot scope, evidence and next checkpoint.'];
  };
}

const experiments = { schedule, cost, release };
const calculate = experiments[lab.dataset.lab]();
function render() {
  result.textContent = calculate().join('\n');
}
lab.append(result);
lab.addEventListener('input', render);
render();
