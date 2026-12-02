// Builds the compact 8-page edition from proposal.html (same content, denser layout).
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const CSS = `
  .cpage{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;padding:12mm 15mm 15mm}
  .cpage:last-child{page-break-after:auto}
  .cpage .content{transform-origin:top left;display:flow-root}
  .cpage .foot{left:15mm;right:15mm;bottom:7mm}
  .cpage h2{font-size:21pt;margin-bottom:3mm}
  .cpage .lead{margin-bottom:4mm;max-width:none}
  .cpage .bar{margin-bottom:4mm}
  .sec{margin-top:7mm}
  .row2{display:grid;grid-template-columns:1fr 1fr;gap:6mm;align-items:start}
  .steps{display:grid;grid-template-columns:repeat(5,1fr);gap:3mm;margin-top:2mm}
  .steps .step{display:block;border:1px solid var(--line);border-radius:2.5mm;background:var(--bg);padding:4mm 3.5mm}
  .steps .step .dot{width:10mm;height:10mm;font-size:11pt;margin-bottom:2.5mm}
  .steps .step .time{text-align:left;margin-top:1.5mm}
  .steps .step p{font-size:8.8pt}
  .cpage .why{grid-template-columns:repeat(3,1fr);gap:3mm}
  .svcgrid{display:grid;grid-template-columns:1fr 1fr;column-gap:7mm}
  .svcgrid .svc{border-bottom:1px solid var(--line)}
  .svcgrid .svc .cols{grid-template-columns:1fr;gap:1.5mm}
  .cpage .toc{grid-template-columns:repeat(4,1fr);gap:2mm}
  .cpage .toc div{grid-template-columns:1fr;padding:2.5mm 3mm}
  .cpage .toc .tn{grid-row:auto;font-size:12pt;line-height:1.1}
  .hero{background:var(--navy);color:#fff;margin:-12mm -15mm 7mm;padding:14mm 15mm 10mm;position:relative;overflow:hidden}
  .hero .stripe{position:absolute;right:-40mm;top:-60mm;width:150mm;height:150mm;border-radius:50%;background:radial-gradient(circle at 30% 30%,#24406a,#14233a 70%)}
  .hero .stripe2{position:absolute;right:16mm;top:12mm;width:38mm;height:38mm;border-radius:50%;border:2.2mm solid var(--orange)}
  .hero h1{color:#fff;font-size:34pt;font-weight:800;letter-spacing:-1px;line-height:1.05;margin:3mm 0 4mm;position:relative}
  .hero .sub{font-size:11.5pt;color:#c7d3e6;max-width:125mm;position:relative;margin-bottom:5mm}
  .hero .services{display:flex;flex-wrap:wrap;gap:2mm;position:relative}
  .hero .services span{border:1px solid #3b5682;border-radius:10mm;padding:1.3mm 3.5mm;font-size:8.5pt;color:#e4ebf6}
  .hero .meta{display:flex;gap:10mm;margin-top:6mm;border-top:1px solid #33496d;padding-top:4mm;position:relative}
  .hero .meta .k{font-size:7pt;letter-spacing:1.8px;text-transform:uppercase;color:var(--orange);font-weight:700}
  .hero .meta .v{font-size:10pt;font-weight:600}
  .cpage.closing .svc-strip{position:static;margin-top:8mm}
  .cpage.closing .terms li{color:#d5deec}
  .cpage.closing .terms li b{color:#fff}
  .cpage.closing h2{font-size:24pt}
`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(__dirname, 'proposal.html'), { waitUntil: 'networkidle' });
  const zooms = await p.evaluate((CSS) => {
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    const S = [...document.querySelectorAll('section.page')];
    const C = S.map(x => [...x.children]);
    const k = (s, i) => C[s][i];
    const ks = (s, a, z) => C[s].slice(a, z + 1);
    const el = (tag, cls, kids = []) => { const e = document.createElement(tag); if (cls) e.className = cls; kids.forEach(c => e.appendChild(c)); return e; };
    const sec = (nodes) => el('div', 'sec', nodes);
    const coverInner = S[0].querySelector('.inner');
    const hero = el('div', 'hero', [el('div', 'stripe'), el('div', 'stripe2'),
      ...['.brand', '.eyebrow', 'h1', '.sub', '.services', '.meta'].map(q => coverInner.querySelector(q))]);
    const svcs = [k(6,3), k(6,4), k(6,5), k(7,3), k(7,4)];
    const plan = [
      { nodes: [hero, ...ks(1, 0, 8)] },                                              // 1 cover + intro
      { nodes: [...ks(2, 0, 6), k(3,1)] },                                            // 2 portfolio intro + cases 1-3
      { nodes: [k(3,0), k(3,2), k(3,3), sec(ks(4, 0, 4))] },                             // 3 cases 4-5 + client work
      { nodes: [...ks(4, 5, 8), sec(ks(5, 0, 9))] },                                      // 4 standard + industries + quick check
      { nodes: [...ks(6, 0, 2), el('div', 'svcgrid', svcs), sec(ks(7, 5, 7))] },      // 6 services
      { nodes: [...ks(8, 0, 2), el('div', 'steps', ks(8, 3, 7)), k(8,8), ...ks(8, 9, 10),
                sec(ks(11, 0, 3))] },                                                 // 7 process + why
      { nodes: [...ks(9, 0, 4), el('div', 'row2', [ks(9,5,6).reduce((d,n)=>{d.appendChild(n);return d;}, el('div')), k(9,8)]), k(9,9),
                sec([...ks(10, 0, 4), el('div', 'row2', [ks(10,5,6).reduce((d,n)=>{d.appendChild(n);return d;}, el('div')), k(10,7)]), ...ks(10, 8, 9)])] }, // 8 SEO + GEO
      { nodes: [...ks(11, 4, 7), sec(ks(12, 0, 8)), k(12, 9)], closing: true },  // 9 terms + next steps
    ];
    // drop "The 4 pillars of SEO" h3 into the pillars column
    const pillarsH = k(9,7);
    const body = document.body; body.innerHTML = '';
    const z = [];
    plan.forEach((pg, i) => {
      const page = el('section', 'cpage' + (pg.closing ? ' closing' : ''));
      const content = el('div', 'content', pg.nodes);
      page.appendChild(content);
      if (pg.strip) page.appendChild(pg.strip);
      const f = el('div', 'foot'); f.innerHTML = `<span>${pg.closing ? 'Thank you for your time and consideration.' : 'Sudharshan M S • Website Development &amp; Digital Marketing'}</span><span>${String(i + 1).padStart(2, '0')}</span>`;
      page.appendChild(f); body.appendChild(page);
    });
    // put pillars heading back above the pillars grid
    const pg = document.querySelectorAll('.row2')[0]; pg.children[1] && pg.insertBefore(el('div','',[pillarsH, pg.children[1]]), null);
    return z;
  }, CSS);

  // second pass after layout: fill TOC + references, then auto-fit each page
  const fit = await p.evaluate(() => {
    const pages = [...document.querySelectorAll('.cpage')];
    const tocNums = { 'Real work': 2, 'Marketing in action': 3, '30-second check': 4, 'What I offer': 5, 'How it works': 6, 'Why choose me': 6, 'Google & ChatGPT': 7, "Let's talk": 8 };
    document.querySelectorAll('.toc > div').forEach(d => { const t = d.querySelector('b').textContent; if (tocNums[t]) d.querySelector('.tn').textContent = String(tocNums[t]).padStart(2, '0'); });
    document.querySelectorAll('i').forEach(i => { if (i.textContent.includes('Explained on pages')) i.textContent = '(Explained on page 7.)'; });
    const mm = 3.7795;
    return pages.map((pg, i) => {
      const c = pg.querySelector('.content');
      const avail = (297 - 12 - 17) * mm, width = (210 - 30) * mm;
      c.style.width = width + 'px';
      const H = (sc) => { c.style.width = (width / sc) + 'px'; return c.scrollHeight * sc; };
      let s = 1;
      if (H(1) > avail) { let lo = 0.5, hi = 1; for (let t = 0; t < 18; t++) { const mid = (lo + hi) / 2; if (H(mid) <= avail) lo = mid; else hi = mid; } s = lo; }
      c.style.width = (width / s) + 'px'; c.style.transform = `scale(${s})`;
      return [i + 1, +s.toFixed(3)];
    });
  });
  console.log(JSON.stringify(fit));
  fs.writeFileSync(path.resolve(__dirname, 'proposal-compact.html'), await p.content());
  await p.pdf({ path: path.resolve(__dirname, 'Sudharshan-MS-Client-Proposal-Compact.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
