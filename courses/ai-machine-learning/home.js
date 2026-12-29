const listings = document.querySelectorAll('.listing');
const feedback = document.querySelector('#feedback');
for (const listing of listings) {
  listing.addEventListener('click', () => {
    for (const choice of listings) choice.setAttribute('aria-pressed', String(choice === listing));
    feedback.textContent = listing.dataset.gap === '60000'
      ? 'Oak is $60,000 above nearby sales. Pine is only $20,000 above. Could a missing room explain the gap?'
      : 'Pine costs more, but its gap is $20,000. Oak’s $60,000 gap makes it the first call.';
  });
}

// Restore the last lesson without changing a visitor’s place on a new visit.
if (location.hash === '#cases') location.replace('#contents');
const resume = document.querySelector('#resume');
function showProgress() {
  const last = window.PROGRESS.last();
  let total = 0;
  for (const unit of document.querySelectorAll('.unit')) {
    let done = 0;
    for (const row of unit.querySelectorAll('[data-key]')) {
      const key = row.dataset.key;
      const complete = window.PROGRESS.done(key);
      row.classList.toggle('complete', complete);
      if (complete) done++;
      if (key === last) {
        resume.href = row.href;
        resume.hash = window.PROGRESS.section();
        resume.textContent = 'Resume · ' + row.querySelector('strong').textContent;
        resume.hidden = false;
      }
    }
    total += done;
    unit.querySelector('.completed').textContent = done ? done + ' complete' : '';
  }
  document.querySelector('#completed').textContent = total ? total + ' complete' : '';
}
window.addEventListener('pageshow', showProgress);
window.addEventListener('storage', showProgress);
showProgress();
function openUnit() {
  const unit = document.getElementById(location.hash.slice(1));
  if (unit?.matches('.unit')) unit.open = true;
}
openUnit();
window.addEventListener('hashchange', openUnit);
