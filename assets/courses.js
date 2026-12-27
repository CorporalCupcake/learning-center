// Resolve course links from the published site or the local workspace.
(() => {
  const script = document.currentScript;
  const root = new URL('../', script.src);
  const courses = [
    ['ai-machine-learning', 'AI & Machine Learning', 'ai-machine-learning/index.html'],
    ['quantum-computing', 'Quantum Computing', 'quantum-computing/index.html'],
    ['blockchain-crypto-stablecoins', 'Blockchain & Crypto', 'blockchain-crypto-stablecoins/index.html'],
    ['project-management', 'Project Management', 'project-management/index.html'],
    ['public-health-epidemiology', 'Public Health', 'public-health-epidemiology/index.html'],
    ['banking-treasury', 'Banking & Treasury', 'banking-treasury/index.html'],
    ['research', 'Research', 'research/index.html'],
    ['presentations', 'Presentations', 'presentations/index.html']
  ];
  const host = document.createElement('div');
  const shadow = host.attachShadow({mode: 'open'});
  shadow.innerHTML = `
    <style>
      :host { display:block; background:#153b34; color:#fff; }
      nav { max-width:84rem; width:92%; margin:auto; display:flex; align-items:center;
        gap:.3rem; padding:.55rem 0; font:500 14px/1.4 var(--type); }
      a { color:#ecf4ed; text-decoration:none; padding:.55rem .8rem; border-radius:.4rem; }
      a:first-child { margin-right:auto; font-weight:700; padding-left:0; }
      a:hover, a:focus-visible { text-decoration:underline; text-underline-offset:.25em; }
      a[aria-current] { background:#e2edbd; color:#173d32; }
      @media(max-width:1380px) {
        nav {display:grid; grid-template-columns:1fr 1fr; font-size:13px}
        a {padding:.42rem .2rem; text-align:center}
        a:first-child {grid-column:1/-1; margin:auto}
      }
      @media print { :host { display:none } }
    </style>
    <nav aria-label="Learning Center"></nav>`;
  const nav = shadow.querySelector('nav');
  function link(label, path) {
    const anchor = document.createElement('a');
    anchor.href = new URL(path, root);
    anchor.textContent = label;
    nav.append(anchor);
    return anchor;
  }
  link('Learning Center', 'index.html');
  for (const [key, label, path] of courses) {
    const anchor = link(label, path);
    if (script.dataset.course === key) anchor.setAttribute('aria-current', 'true');
  }
  document.body.prepend(host);

  // Only pages with authored LaTeX need the site’s offline KaTeX bundle.
  // Public Health lectures already load it and have their own delimiters.
  document.addEventListener('DOMContentLoaded', () => {
    const main = document.querySelector('main');
    if (!main || window.renderMathInElement) return;
    const text = main.textContent;
    if (!text.includes('\\(') && !text.includes('\\[')) return;
    const vendor = new URL('public-health-epidemiology/assets/vendor/katex/', root);
    const style = document.createElement('link');
    style.rel = 'stylesheet';
    style.href = new URL('katex.min.css', vendor);
    document.head.append(style);

    function load(name) {
      const tag = document.createElement('script');
      tag.async = false;
      tag.src = new URL(name, vendor);
      document.head.append(tag);
      return tag;
    }
    load('katex.min.js');
    load('auto-render.min.js').addEventListener('load', () => {
      window.renderMathInElement(main, {
        delimiters: [
          {left: '\\[', right: '\\]', display: true},
          {left: '\\(', right: '\\)', display: false}
        ],
        ignoredTags: ['script', 'style', 'noscript', 'textarea', 'pre', 'code',
          'samp', 'kbd', 'option', 'output', 'svg', 'math'],
        ignoredClasses: ['katex', 'katex-display'],
        throwOnError: false
      });
    });
  }, {once: true});
})();
