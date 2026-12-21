if (location.protocol === 'file:') document.querySelector('#local-library').hidden = false;

// Preserve bookmarks to the original catalog after moving it off the homepage.
if (location.hash.startsWith('#track-')) {
  location.replace(document.querySelector('a[href$="catalog.html"]').href + location.hash);
}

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

function selectPath() {
  const active = location.hash === '#cases' ? '#cases' : '#contents';
  for (const link of document.querySelectorAll('.paths a')) {
    const selected = link.hash === active;
    document.querySelector(link.hash).hidden = !selected;
    if (selected) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
selectPath();
window.addEventListener('hashchange', selectPath);
