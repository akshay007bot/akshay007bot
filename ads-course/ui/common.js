// Shared state + widgets for the replica screens.
const S = {};
const hooks = [];
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];

function go(id) {
  $$('.screen').forEach(s => s.classList.toggle('on', s.id === 's-' + id));
  S.screen = id;
  closeDD();
  refresh();
}
function pick(el) {
  const g = el.dataset.g;
  $$(`[data-g="${g}"]`).forEach(o => o.classList.toggle('sel', o === el));
  S[g] = el.dataset.v;
  refresh();
}
function setPick(g, v) { const el = $(`[data-g="${g}"][data-v="${v}"]`); if (el) pick(el); }
function tog(el, v) {
  if (typeof el === 'string') el = $(el);
  const on = v === undefined ? !el.classList.contains('on') : v;
  el.classList.toggle('on', on);
  if (el.id) S[el.id.replace(/-/g, '_')] = on;
  refresh();
}
function openDD(el, ev) {
  if (ev) ev.stopPropagation();
  const was = el.classList.contains('open');
  closeDD();
  el.classList.toggle('open', !was);
}
function closeDD() { $$('.dd.open').forEach(d => d.classList.remove('open')); }
function choose(ev, opt) {
  if (ev) ev.stopPropagation();
  const dd = opt.closest('.dd');
  const v = opt.dataset.v || opt.querySelector('b')?.textContent ||
    [...opt.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
  dd.querySelector('.val').textContent = v;
  dd.querySelectorAll('.opt-i').forEach(o => o.classList.toggle('sel', o === opt));
  dd.classList.remove('open');
  if (dd.id) S[dd.id.replace(/-/g, '_')] = v;
  refresh();
}
function show(id, on = true) { const e = document.getElementById(id); if (e) e.classList.toggle('hide', !on); refresh(); }
function cond(expr) {
  const one = c => {
    c = c.trim();
    if (c.startsWith('!')) return !one(c.slice(1));
    const [k, v] = c.split('=');
    return v === undefined ? !!S[k] : String(S[k]) === v;
  };
  return expr.split('|').some(part => part.split('&').every(one));
}
function refresh() {
  $$('[data-show]').forEach(el => el.classList.toggle('hide', !cond(el.dataset.show)));
  $$('[data-text]').forEach(el => {
    const v = S[el.dataset.text];
    if (v !== undefined && v !== '') el.textContent = v;
  });
  hooks.forEach(h => h());
}
document.addEventListener('input', e => {
  const b = e.target.dataset && e.target.dataset.bind;
  if (b) { S[b] = e.target.value; refresh(); }
});
document.addEventListener('click', () => closeDD());
window.addEventListener('DOMContentLoaded', () => {
  $$('input[data-bind],textarea[data-bind]').forEach(i => { if (i.value) S[i.dataset.bind] = i.value; });
  $$('.sel[data-g]').forEach(o => S[o.dataset.g] = o.dataset.v);
  $$('.sw.on[id],.cb.on[id]').forEach(o => S[o.id.replace(/-/g, '_')] = true);
  refresh();
});
// Sets an input value programmatically (used by scripts to pre-fill).
function fill(sel, v) { const el = $(sel); el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }
