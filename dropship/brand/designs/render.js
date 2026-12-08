// Renders print files (transparent PNG). Usage: node render.js  (from this folder)
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2700, height: 2700 } });
  await p.goto('file://' + __dirname + '/designs.html');
  for (const [id, file] of [['chai', 'cutting-chai-club'], ['masala', 'adrak-elaichi-masala'], ['pani', 'pani-pi-lo'], ['sipper', 'pani-pi-lo-time-marker'], ['adrak', 'couple-adrak'], ['elaichi', 'couple-elaichi'], ['tumbler', 'iced-chai-era']]) {
    await p.evaluate(i => { document.querySelectorAll('.art').forEach(e => e.classList.toggle('show', e.id === i)); }, id);
    await p.locator('#' + id).screenshot({ path: `${file}.png`, omitBackground: true });
  }
  await b.close();
})();
