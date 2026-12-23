// Page behaviour: smooth scroll, page changes that keep the 3D scene running, menu, blog filter, enquiry form.
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const preview = document.documentElement.hasAttribute('data-preview');
const main = $('main'), menu = $('#menu'), veil = $('#veil');
let scene, lenis, sections = [], reveal, ticking = false, pages;

// ---- scroll -> scene ----
function measure() { sections = $$('[data-x]', main).map(el => ({ el, x: +el.dataset.x, s: +(el.dataset.scatter || 0) })); }
function sync() {
  ticking = false;
  const page = main.firstElementChild; if (!page) return;
  const y = scrollY, h = innerHeight, from = +page.dataset.from, to = +page.dataset.to, wide = innerWidth > 900;
  const end = page.dataset.land ? $('#land').offsetTop + $('#land').offsetHeight - h : main.offsetHeight - h;
  const t = Math.min(1, Math.max(0, y / Math.max(1, end)));
  let best = sections[0], gap = 1e9;
  for (const s of sections) { const r = s.el.getBoundingClientRect(), d = r.top <= h / 2 && r.bottom >= h / 2 ? 0 : Math.min(Math.abs(r.top - h / 2), Math.abs(r.bottom - h / 2)); if (d < gap) { gap = d; best = s; } }
  const past = Math.min(1, Math.max(0, y / (h * .8)));
  // inner pages fade the scene for reading; phones dim it behind text
  let dim = page.dataset.land ? (wide ? 0 : .7 * past) : past * (wide ? .86 : .92);
  if (page.dataset.land) { const l = $('#land').getBoundingClientRect(); if (l.top < h * .6) dim = 0; if (y > end + 40) dim = Math.min(1, (y - end) / h); }
  veil.style.opacity = dim;
  document.body.classList.toggle('moved', y > 30);
  if (scene) { Object.assign(scene.target, { p: still ? from : from + (to - from) * t, x: wide && best ? best.x : 0, y: wide ? (best?.el.id === 'land' ? -.3 : 0) : best?.el.id === 'land' ? -.34 : y < h * .5 ? .5 : 0, scatter: best ? best.s : 0, dim: page.dataset.land ? 0 : dim }); scene.draw(); }
}
const ask = () => { if (!ticking) { ticking = true; requestAnimationFrame(sync); } };
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);

// ---- per-page set-up ----
function start() {
  measure(); reveal?.disconnect();
  if (!still) {
    reveal = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); reveal.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
    $$('.rise', main).forEach(e => reveal.observe(e));
  } else $$('.rise', main).forEach(e => e.classList.add('in'));
  const here = main.firstElementChild.dataset.path;
  $$('nav a').forEach(a => a.dataset.path && (here.startsWith(a.dataset.path) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')));
  blog(); form(); sync();
}
function show(html, title, hash) {
  main.innerHTML = html; if (title) document.title = title;
  menu.close?.(); const at = hash && document.getElementById(hash);
  lenis ? (lenis.resize(), lenis.scrollTo(at || 0, { immediate: true, force: true })) : scrollTo(0, at ? at.offsetTop : 0);
  start(); main.focus({ preventScroll: true });
}

// ---- page changes ----
async function visit(url, push = true) {
  try {
    document.body.classList.add('busy');
    const r = await fetch(url); if (!r.ok) throw 0;
    const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
    if (push) history.pushState({}, '', url);
    show($('main', doc).innerHTML, doc.title, new URL(url).hash.slice(1));
  } catch { location.href = url; } finally { document.body.classList.remove('busy'); }
}
if (preview) {
  const home = { t: document.title, h: main.innerHTML };
  const go = async () => {
    const k = location.hash.slice(1); if (k === 'main') return;
    if (!k || k === 'home') return show(home.h, home.t);
    document.body.classList.add('busy');
    try { pages ||= await (await fetch('pages.json')).json(); const p = pages.find(p => p.k === k); p ? show(p.h, p.t) : show(home.h, home.t); }
    catch { document.body.classList.remove('busy'); return; }
    document.body.classList.remove('busy');
  };
  addEventListener('hashchange', go); if (location.hash.length > 1) go();
} else if (location.protocol !== 'file:') {
  document.addEventListener('click', e => {
    const a = e.target.closest('a'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button || a.target || a.origin !== location.origin || !a.hasAttribute('data-in')) return;
    e.preventDefault(); visit(a.href);
  });
  let path = location.pathname; addEventListener('popstate', () => { if (location.pathname !== path || !location.hash) visit(location.href, false); path = location.pathname; });
}
$('#open').onclick = () => { menu.showModal(); lenis?.stop(); };
$('#close').onclick = () => menu.close();
menu.addEventListener('close', () => lenis?.start());
menu.addEventListener('click', e => { if (e.target.closest('a')) menu.close(); });

// ---- blog filter ----
function blog() {
  const q = $('#find', main); if (!q) return;
  const rows = $$('.posts li', main), none = $('#none', main);
  const run = () => { const w = q.value.toLowerCase().split(/\s+/).filter(Boolean); let n = 0; rows.forEach(r => { const ok = w.every(x => r.textContent.toLowerCase().includes(x)); r.hidden = !ok; n += ok; }); none.hidden = n > 0; $('#count', main).textContent = n + (n === 1 ? ' guide' : ' guides'); };
  q.oninput = run;
}

// ---- enquiry: writes the message, the visitor sends it from WhatsApp or email ----
function form() {
  const f = $('#enquiry', main); if (!f) return;
  const save = () => { try { sessionStorage.zEnquiry = JSON.stringify(Object.fromEntries(new FormData(f))); } catch {} };
  try { const d = JSON.parse(sessionStorage.zEnquiry || '{}'); for (const k in d) if (f.elements[k]) f.elements[k].value = d[k]; } catch {}
  f.addEventListener('input', () => { save(); $('#ready', main).hidden = true; });
  f.addEventListener('submit', e => {
    e.preventDefault(); const d = Object.fromEntries(new FormData(f));
    const text = `Hello Zubrify, I'm ${d.name}${d.company ? ' from ' + d.company : ''}.\n\nI need: ${d.service}\n\n${d.message}`;
    $('#wa', main).href = 'https://wa.me/254794300380?text=' + encodeURIComponent(text);
    $('#em', main).href = 'mailto:info@zubrify.com?subject=' + encodeURIComponent('Project enquiry: ' + d.service) + '&body=' + encodeURIComponent(text);
    $('#text', main).textContent = text; const r = $('#ready', main); r.hidden = false; r.focus();
  });
}

start();
if (!still) import('./vendor/lenis.mjs').then(({ default: Lenis }) => {
  lenis = new Lenis({ lerp: .1, anchors: false }); const loop = t => { lenis.raf(t); requestAnimationFrame(loop); }; requestAnimationFrame(loop);
}).catch(() => {});
import('./scene.js').then(m => {
  scene = m.createScene($('#scene'), JSON.parse($('#blades').textContent), still); window.zubrifyScene = scene;
  sync(); document.body.classList.add('ready');
}).catch(e => { console.warn('3D scene unavailable, showing the flat version.', e); document.body.classList.add('flat'); });
