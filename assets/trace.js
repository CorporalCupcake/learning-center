(() => {
  const panel = document.querySelector('.trace');
  const form = panel.querySelector('form');
  const feedback = form.querySelector('.feedback');
  const expected = panel.querySelector('samp').textContent;
  const solution = panel.querySelector('.walkthrough');
  const onPaper = !panel.querySelector('pre');
  const numeric = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i;

  form.hidden = false;
  form.addEventListener('input', () => {
    feedback.textContent = '';
    solution.open = false;
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const raw = form.elements.guess.value.trim().replace(/^−/, '-');
    const value = form.dataset.kind === 'number' && /^[+-]?\d{1,3}(,\d{3})+(\.\d+)?$/.test(raw)
      ? raw.replaceAll(',', '') : raw;
    const reason = form.querySelector('input[name="reason"]:checked');
    if (!value || !reason) {
      feedback.textContent = 'Enter your prediction and choose an explanation.';
      return;
    }
    const word = value.toLowerCase();
    const prediction = onPaper && /^(Yes|No)$/.test(expected)
      ? ({true: 'yes', false: 'no'})[word] || word : word;
    const outputOK = form.dataset.kind === 'number'
      ? numeric.test(value) && Number(value) === Number(expected)
      : prediction === expected.toLowerCase();
    const reasonOK = reason.value === form.dataset.reason;
    if (outputOK && reasonOK) {
      feedback.textContent = 'Both correct. The explanation is open below.';
      solution.open = true;
    } else if (outputOK) {
      feedback.textContent = 'Your prediction is right. Revisit what the result means.';
    } else if (reasonOK) {
      feedback.textContent = !onPaper ? 'Your reasoning is right. Trace the values again up to print().'
        : form.dataset.kind === 'number' ? 'Your reasoning is right. Check the arithmetic and units.'
        : 'Your reasoning is right. Check which outcome the question asks for.';
    } else {
      feedback.textContent = 'Try both again, or open the walkthrough to see how the answer follows.';
    }
  });
})();
