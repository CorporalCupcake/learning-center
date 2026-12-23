const query = document.querySelector('#query');
const statusLine = document.querySelector('#matches');
const groups = Array.from(document.querySelectorAll('[data-topic-group]'), disclosure => ({
  disclosure,
  rows: Array.from(disclosure.querySelectorAll('li'), row => ({
    row,
    text: [row.textContent, row.dataset.terms].join(' ').toLowerCase()
  }))
}));

function filterTopics() {
  const term = query.value.trim().toLowerCase();
  const words = term.split(/\s+/);
  let total = 0;
  for (const {disclosure, rows} of groups) {
    let count = 0;
    for (const {row, text} of rows) {
      row.hidden = !words.every(word => text.includes(word));
      if (!row.hidden) count++;
    }
    disclosure.hidden = count === 0;
    disclosure.open = Boolean(term) && count > 0;
    total += count;
  }
  statusLine.textContent = !term ? '' : total ? total.toLocaleString() + (total === 1 ? ' result' : ' results')
    : 'No matches. Try a shorter term or another spelling.';
}

query.addEventListener('input', filterTopics);
window.addEventListener('pageshow', filterTopics);
filterTopics();
