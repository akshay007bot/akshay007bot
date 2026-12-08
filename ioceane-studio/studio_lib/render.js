// Screenshot each HTML page at 2x after auto-fitting text. Usage: node render.js job.json
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const report = [];
  for (const p of job.pages) {
    const page = await browser.newPage({ viewport: { width: p.w, height: p.h }, deviceScaleFactor: job.scale || 2 });
    await page.goto('file://' + p.html, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
    const r = await page.evaluate(() => window.__fit());
    await page.screenshot({ path: p.out, type: p.out.endsWith('.jpg') ? 'jpeg' : 'png', quality: p.out.endsWith('.jpg') ? 92 : undefined });
    report.push({ name: p.name, out: p.out, ...r });
    await page.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(report));
})().catch(e => { console.error(e); process.exit(1); });
