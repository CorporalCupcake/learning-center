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
    // Distinguish a correct conclusion from a correct explanation. The worked
    // solution below supplies the case-specific reasoning even on a partial hit.
    solution.open = true;
    if (outputOK && reasonOK) {
      feedback.textContent = 'Your prediction and explanation both fit.';
    } else if (outputOK) {
      feedback.textContent = 'Keep your prediction. Which step in the explanation below conflicts with the reason you chose?';
    } else if (reasonOK) {
      feedback.textContent = onPaper
        ? 'Keep your explanation. Compare your answer with the steps below and find the first difference.'
        : 'Your explanation fits. Trace the values below to see what reaches print().';
    } else {
      feedback.textContent = 'Revisit both parts. Find the first step below where your prediction changes, then reconsider the reason.';
    }
  });
})();
