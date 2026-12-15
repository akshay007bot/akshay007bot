const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(__dirname, 'proposal.html'), { waitUntil: 'networkidle' });
  await p.pdf({ path: path.resolve(__dirname, 'Sudharshan-MS-Client-Proposal.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  // overflow check
  const over = await p.$$eval('.page', ps => ps.map((el, i) => [i + 1, el.scrollHeight > el.clientHeight + 1, el.scrollHeight, el.clientHeight]));
  console.log(JSON.stringify(over));
  await b.close();
})();
