// node ovl.js jobs.json  -> renders each {out, html} at 1080x1920 with a transparent background (brand fonts via pack CSS)
const { chromium } = require('playwright');
const fs = require('fs');
const FONTS = '/home/user/akshay007bot/ioceane-studio/pack/_fonts/';
const css = fs.readdirSync(FONTS).filter(f => f.endsWith('.css')).map(f => fs.readFileSync(FONTS + f, 'utf8')).join('\n');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const j of jobs) {
    const tmp = j.out + '.html';
    fs.writeFileSync(tmp, `<!doctype html><html><head><meta charset="utf-8"><style>${css}
      html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;-webkit-font-smoothing:antialiased}
      *{box-sizing:border-box}</style></head><body>${j.html}</body></html>`);
    await p.goto('file://' + require('path').resolve(tmp), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: j.out, omitBackground: !j.opaque }); fs.unlinkSync(tmp);
  }
  await b.close();
})();
