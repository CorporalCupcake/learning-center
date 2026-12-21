// Resolve the same course links from the published library or the local workspace.
(() => {
  const script = document.currentScript;
  const root = new URL('../', script.src);
  const local = root.protocol === 'file:';
  const courses = [
    ['story', 'AI · Conversational', 'conversational/index.html'],
    ['catalog', 'Gulf Bank AI', 'catalog.html'],
    ['quantum', 'Quantum Computing', 'quantum/index.html'],
    ['health', 'Public Health', local ? '../../Public%20Health/index.html' : 'https://corporalcupcake.github.io/public-health/']
  ];
  const host = document.createElement('div');
  const shadow = host.attachShadow({mode: 'open'});
  shadow.innerHTML = `
    <style>
      :host { display:block; background:#153b34; color:#fff; }
      nav { max-width:70rem; width:92%; margin:auto; display:flex; align-items:center;
        gap:.3rem; padding:.55rem 0; font:500 14px/1.4 system-ui,sans-serif; }
      a { color:#ecf4ed; text-decoration:none; padding:.55rem .8rem; border-radius:.4rem; }
      a:first-child { margin-right:auto; font-weight:700; padding-left:0; }
      a:hover, a:focus-visible { text-decoration:underline; text-underline-offset:.25em; }
      a[aria-current] { background:#e2edbd; color:#173d32; }
      @media(max-width:850px) {
        nav {display:grid; grid-template-columns:1fr 1fr; font-size:13px}
        a {padding:.42rem .2rem; text-align:center}
        a:first-child {grid-column:1/-1; margin:auto}
      }
      @media print { :host { display:none } }
    </style>
    <nav aria-label="Learning Library"></nav>`;
  const nav = shadow.querySelector('nav');
  function link(label, path) {
    const anchor = document.createElement('a');
    anchor.href = new URL(path, root);
    anchor.textContent = label;
    nav.append(anchor);
    return anchor;
  }
  link('Learning Library', 'index.html');
  for (const [key, label, path] of courses) {
    const anchor = link(label, path);
    if (script.dataset.course === key) anchor.setAttribute('aria-current', 'true');
  }
  document.body.prepend(host);
})();
