// Rasterise any logo (svg/png/webp/jpg) to a transparent PNG 600 px tall, so Python can trim and measure it.
// Usage: node logo.js <in> <out.png>
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const [, , inp, out] = process.argv;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 3000, height: 700 } });
  const ext = path.extname(inp).slice(1).replace('jpg', 'jpeg').replace('svg', 'svg+xml');
  const data = 'data:image/' + ext + ';base64,' + fs.readFileSync(inp).toString('base64');
  await p.setContent(`<html><body style="margin:0;background:transparent"><img id=i src="${data}" style="height:600px;width:auto;max-width:2900px;display:block;margin:50px"></body></html>`);
  await p.waitForFunction(() => document.getElementById('i').complete);
  const el = await p.$('#i'); await el.screenshot({ path: out, omitBackground: true });
  await b.close(); console.log('logo', out);
})();
