(() => {
  const panel = document.querySelector('.trace');
  const form = panel.querySelector('form');
  const feedback = form.querySelector('.feedback');
  const expected = panel.querySelector('samp').textContent;
  const solution = panel.querySelector('details');
  const numeric = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i;

  form.hidden = false;
  form.addEventListener('input', () => {
    feedback.textContent = '';
    solution.open = false;
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const value = form.elements.guess.value.trim();
    const reason = form.querySelector('input[name="reason"]:checked');
    if (!value || !reason) {
      feedback.textContent = 'Enter your prediction and choose an explanation.';
      return;
    }
    const outputOK = form.dataset.kind === 'number'
      ? numeric.test(value) && Number(value) === Number(expected)
      : value === expected;
    const reasonOK = reason.value === form.dataset.reason;
    if (outputOK && reasonOK) {
      feedback.textContent = 'Both correct. Check the walkthrough below.';
      solution.open = true;
    } else if (outputOK) {
      feedback.textContent = 'Correct output. Revisit the purpose of the calculation.';
    } else if (reasonOK) {
      feedback.textContent = 'Your reasoning is right. Trace the values again up to print().';
    } else {
      feedback.textContent = 'Try both again. Write down each value as it changes, or open the walkthrough.';
    }
  });
})();
