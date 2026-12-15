// Render the overlay page to opaque JPEG frames (page defines window.render(t)).
// Frames:  node render.js <page.html> <outdir> frames <start> <end> [fps=30]   -> 00000.jpg ...
// Preview: node render.js <page.html> <outdir> preview 1.2,5,9.5               -> p_<t>.jpg
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const [, , page, outdir, mode, a, b2, fpsArg] = process.argv; const fps = +(fpsArg || 30);
(async () => {
  fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await p.goto('file://' + path.resolve(page)); await p.evaluate(() => document.fonts.ready);
  await p.waitForFunction(() => [...document.images].every(i => i.complete), null, { timeout: 30000 }).catch(() => console.error('some images did not load'));
  await p.waitForTimeout(400);
  if (mode === 'preview') {
    for (const t of a.split(',')) { await p.evaluate(t => render(t), +t); await p.screenshot({ path: `${outdir}/p_${String(Math.round(t * 100)).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 82 }); }
  } else {
    for (let f = +a; f < +b2; f++) { await p.evaluate(t => render(t), f / fps); await p.screenshot({ path: `${outdir}/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 }); }
  }
  await b.close();
})();
