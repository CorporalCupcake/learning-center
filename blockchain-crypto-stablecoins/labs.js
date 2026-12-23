'use strict';

const lab = document.querySelector('[data-lab]');
const result = document.createElement('output');
result.setAttribute('aria-live', 'polite');

function description(text) {
  const paragraph = document.createElement('p');
  paragraph.textContent = text;
  lab.append(paragraph);
}

function field(labelText, control) {
  const label = document.createElement('label');
  label.append(labelText, control);
  lab.append(label);
}

function slider(labelText, min, max, initial) {
  const control = document.createElement('input');
  Object.assign(control, { type: 'range', min, max, value: initial, step: 1 });
  const value = document.createElement('span');
  field(labelText, control);
  control.parentElement.append(value);
  function read() {
    value.textContent = control.value;
    return control.valueAsNumber;
  }
  return read;
}

function select(labelText, options) {
  const control = document.createElement('select');
  for (const [value, text] of Object.entries(options)) control.add(new Option(text, value));
  field(labelText, control);
  return () => control.value;
}

function reserves() {
  description('The issuer owes $100m and has $25m in cash and $75m face value in bills. Start with a $35m redemption request. Then allow $20m face value of bills to be sold today at a 2% discount.');
  const requested = slider('Redemption requests ($m)', 0, 100, 35);
  const saleable = slider('Bills saleable today ($m face value)', 0, 75, 0);
  const discount = slider('Bill sale discount (%)', 0, 20, 2);
  const dollars = (amount) => '$' + amount.toFixed(1) + 'm';
  return () => {
    const factor = 1 - discount() / 100;
    const stressedBacking = 25 + 75 * factor;
    const availableToday = 25 + saleable() * factor;
    const gap = Math.max(0, requested() - availableToday);
    return [
      'Stressed reserve coverage: ' + stressedBacking.toFixed(1) + '% of $100m owed',
      'Proceeds available today: ' + dollars(availableToday),
      'Immediate redemption shortfall: ' + dollars(gap)
    ];
  };
}

function route() {
  description('Both routes deliver AED 100,000. Costs use a common FX benchmark. The stages run in sequence in this fictional example.');
  const scenario = select('Token payout condition', {
    normal: 'Normal',
    hold: '180-minute payout hold',
    manual: 'Payout hold and manual repair'
  });
  return () => {
    const condition = scenario();
    const delay = condition === 'normal' ? 0 : condition === 'hold' ? 180 : 240;
    const repairCost = condition === 'manual' ? 45 : 0;
    const onRamp = 20;
    const chain = 2;
    const payout = 50 + delay;
    const tokenCost = 70 + 5 + 35 + repairCost;
    return [
      'Existing route: 100 minutes to usable AED · SAR 125',
      'Token route: ' + (onRamp + chain + payout) + ' minutes to usable AED · SAR ' + tokenCost,
      'Token timing: ' + onRamp + ' min in · ' + chain + ' min on-chain · ' + payout + ' min out',
      'Token cost: SAR 70 FX and entry + SAR 5 network + SAR 35 payout + SAR ' + repairCost + ' repair'
    ];
  };
}

function reconcile() {
  description('Match payment reference PAY-024 for an AED 100,000 supplier credit. Try each incoming event and identify the next evidence to obtain.');
  const receipts = {
    pending: {
      label: 'Final token transfer, no payout evidence',
      chain: 'Expected token movement finalized',
      payout: 'Payout acknowledgement missing',
      action: 'Keep pending. Query the partner using PAY-024 before deciding whether a payout instruction needs retrying.'
    },
    short: {
      label: 'Bank reports a short credit',
      chain: 'Expected token movement finalized',
      payout: 'PAY-024 credited AED 99,950',
      action: 'Hold the exception open. Check the fee agreement, FX booking and partner records before posting a correction.'
    },
    match: {
      label: 'Both payment legs match',
      chain: 'Expected token movement finalized',
      payout: 'PAY-024 credited AED 100,000',
      action: 'Reconcile and close the payment after matching the bank and chain records.'
    }
  };
  const receipt = select('Incoming event', Object.fromEntries(
    Object.entries(receipts).map(([key, record]) => [key, record.label])
  ));
  return () => {
    const record = receipts[receipt()];
    return [record.chain, record.payout, record.action];
  };
}

function ladder() {
  description('Amounts in $ millions. Start with 20 cash and 80 in bills. Requests are 15, 10 and 20. Sell 30 face value of bills.');
  const frozen = slider('Cash inaccessible through Monday', 0, 20, 0);
  const discount = slider('Sale discount (%)', 0, 10, 1);
  const settlement = select('Sale proceeds arrive', {Monday: 'Monday', Tuesday: 'Tuesday'});
  return () => {
    const cash = 20 - frozen();
    const loss = 30 * discount() / 100;
    const received = settlement() === 'Monday' ? 30 - loss : 0;
    const queue = requests => Math.max(0, requests - cash).toFixed(1);
    return [
      'Unpaid Friday $' + queue(15) + 'm · Saturday $' + queue(25) + 'm',
      'Unpaid Monday $' + Math.max(0, 45 - cash - received).toFixed(1) + 'm',
      'Cash left available Monday $' + Math.max(0, cash + received - 45).toFixed(1) + 'm',
      'Loss on sale $' + loss.toFixed(1) + 'm · frozen cash assumed recoverable'
    ];
  };
}

function margin() {
  description('Annual fixed costs are SAR 200,000. Each payment saves SAR 15 before review costs.');
  const volume = slider('Annual payments (thousands)', 1, 100, 25);
  const repairs = slider('Payments needing repair (%)', 0, 30, 4);
  return () => {
    const contribution = 15 - 3 - 50 * repairs() / 100;
    return [
      'Contribution per payment SAR ' + contribution.toFixed(2),
      'Annual net SAR ' + (volume() * 1000 * contribution - 200000).toLocaleString('en-US'),
      contribution > 0 ? 'Break-even at ' + Math.ceil(200000 / contribution).toLocaleString('en-US') + ' payments'
        : 'No volume covers fixed costs at this contribution.'
    ];
  };
}

const setUp = { reserves, route, reconcile, ladder, margin };
const calculate = setUp[lab.dataset.lab]();
function render() {
  result.textContent = calculate().join('\n');
}
lab.append(result);
lab.addEventListener('input', render);
render();
