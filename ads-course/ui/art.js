// CSS/SVG-made ad creatives (no stock photos) for the fictional brand "Bloom Kurtis".
function kurti(color, trim) {
  return `<svg class="k" viewBox="0 0 120 220" preserveAspectRatio="xMidYMax meet">
  <circle cx="60" cy="26" r="17" fill="#f1c7a3"/><path d="M43 22q17-22 34 0q-2-18-17-18t-17 18z" fill="#2b1a12"/>
  <path d="M38 52q22-12 44 0l14 40-8 4 4 120H28l4-120-8-4z" fill="${color}"/>
  <path d="M52 50l8 16 8-16" fill="none" stroke="${trim}" stroke-width="3"/>
  <path d="M32 140h56M30 180h60" stroke="${trim}" stroke-width="4" stroke-dasharray="6 5"/>
  <rect x="44" y="216" width="10" height="4" fill="#2b1a12"/><rect x="66" y="216" width="10" height="4" fill="#2b1a12"/></svg>`;
}
const ARTS = {
  a: { cls: '', k: ['#ffd166', '#7b1e3c'], t: 'FESTIVE SALE', s: 'Flat 40% OFF', f: 'Kurtis from ₹599' },
  b: { cls: 'b', k: ['#ff8fab', '#0f4c5c'], t: 'NEW ARRIVALS', s: 'Cotton Kurtis', f: 'Free shipping' },
  c: { cls: 'c', k: ['#ffe5ec', '#3d2c8d'], t: 'WEDDING EDIT', s: 'Silk & Zari', f: 'Shop now' },
  d: { cls: 'd', k: ['#fff3b0', '#9a031e'], t: 'BUY 2 GET 1', s: 'This weekend', f: 'Use code BLOOM' },
  e: { cls: 'b', k: ['#caffbf', '#0f4c5c'], t: 'OFFICE WEAR', s: 'Under ₹999', f: 'Easy returns' },
  f: { cls: 'c', k: ['#ffd6a5', '#3d2c8d'], t: 'BULK ORDERS', s: 'For boutiques', f: 'Get a quote' },
};
function artHTML(key, h, scale = 1) {
  const a = ARTS[key];
  return `<div class="art ${a.cls}" style="height:${h}px">${kurti(a.k[0], a.k[1])}
    <div class="t1"><div style="font-size:${13 * scale}px;opacity:.9">BLOOM KURTIS</div>
    <div style="font-size:${30 * scale}px;line-height:1.05;margin-top:${6 * scale}px">${a.t}</div>
    <div style="font-size:${20 * scale}px;margin-top:${6 * scale}px;color:#ffe08a">${a.s}</div>
    <div style="font-size:${13 * scale}px;margin-top:${10 * scale}px;display:inline-block;background:#fff;color:#7b1e3c;padding:${5 * scale}px ${10 * scale}px;border-radius:20px">${a.f}</div></div></div>`;
}
function paintArts() {
  document.querySelectorAll('[data-art]').forEach(el => {
    el.innerHTML = artHTML(el.dataset.art, +el.dataset.h || 200, +el.dataset.s || 1);
  });
}
window.addEventListener('DOMContentLoaded', paintArts);
