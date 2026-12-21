const query = document.querySelector('#query');
const statusLine = document.querySelector('#matches');
const groups = Array.from(document.querySelectorAll('main section'), section => ({
  section,
  rows: Array.from(section.querySelectorAll('li'), row => ({
    row,
    text: [row.textContent, row.dataset.terms].join(' ').toLowerCase()
  }))
}));

function filterTopics() {
  const words = query.value.trim().toLowerCase().split(/\s+/);
  let total = 0;
  for (const {section, rows} of groups) {
    let count = 0;
    for (const {row, text} of rows) {
      row.hidden = !words.every(word => text.includes(word));
      if (!row.hidden) count++;
    }
    section.hidden = count === 0;
    total += count;
  }
  statusLine.textContent = total ? total.toLocaleString() + (total === 1 ? ' result' : ' results')
    : 'No matches. Try a shorter term or another spelling.';
}

query.addEventListener('input', filterTopics);
window.addEventListener('pageshow', filterTopics);
filterTopics();
