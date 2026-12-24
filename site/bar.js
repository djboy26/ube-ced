/* the bar on phones (DJ, 10 Dec 2026): one row, Universal Basic Energy, Calculate and a Menu button that opens the six stops under it.
   The page is told how tall the closed bar is, so opening the menu never moves the page. */
(() => {
  'use strict';
  const nav = document.querySelector('nav[aria-label]'); if (!nav) return;
  const bar = nav.closest('header'), root = document.documentElement.style, narrow = matchMedia('(max-width: 599.98px)');
  if (!nav.id) nav.id = 'stops';
  const da = document.documentElement.lang === 'da';

  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'mbtn'; btn.textContent = 'Menu';
  btn.setAttribute('aria-controls', nav.id); btn.setAttribute('aria-expanded', 'false');
  bar.appendChild(btn);
  const setOpen = (on) => {
    bar.classList.toggle('open', on);
    btn.setAttribute('aria-expanded', String(on));
    btn.textContent = on ? (da ? 'Luk' : 'Close') : 'Menu';
  };
  btn.addEventListener('click', () => setOpen(!bar.classList.contains('open')));
  nav.addEventListener('click', (e) => { if (e.target.closest('a')) setOpen(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && bar.classList.contains('open')) { setOpen(false); btn.focus(); } });
  document.addEventListener('click', (e) => { if (bar.classList.contains('open') && !bar.contains(e.target)) setOpen(false); });
  narrow.addEventListener && narrow.addEventListener('change', () => setOpen(false));

  // the language link keeps the reader at the same part of the page
  const lang = nav.querySelector('a.lang');
  if (lang) lang.addEventListener('click', () => { const c = nav.querySelector('a[aria-current][href^="#"]'); lang.hash = c ? c.getAttribute('href') : location.hash; });

  let last = '';
  const fit = () => {
    if (bar.classList.contains('open')) return;
    const v = narrow.matches ? Math.ceil(bar.getBoundingClientRect().height) + 'px' : '';
    if (v === last) return; last = v;
    if (v) root.setProperty('--barh', v); else root.removeProperty('--barh');
  };
  fit();
  if ('ResizeObserver' in window) new ResizeObserver(fit).observe(bar);
  addEventListener('resize', fit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
