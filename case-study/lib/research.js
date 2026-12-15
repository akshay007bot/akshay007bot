// Research step: read the iOceane case-study page and the client's live site.
// Usage: node research.js <slug> <workdir> [clientUrl]
// Writes into <workdir>/research/:
//   cs.txt                 case-study page text (the ONLY facts about iOceane's work)
//   client.txt             client home page text (client's own proof points)
//   client_desk_top.png, client_desk_full.png, client_mob_top.png, client_mob_full.png
//   photos/NN.jpg          the client's own large images (>= 700 px wide), best first
//   logo_src.*             best client logo candidate
//   research.json          summary: title, client url, sections, numbers found, photos, logo
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [, , slug, work, clientArg] = process.argv;
if (!slug || !work) { console.error('usage: node research.js <slug> <workdir> [clientUrl]'); process.exit(1); }
const R = path.join(work, 'research'); fs.mkdirSync(path.join(R, 'photos'), { recursive: true });
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36';

async function scroll(p) {
  for (let y = 0; y < 14000; y += 700) { await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(110); }
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(900);
}
async function fetchTo(ctx, url, file) {
  try {
    const r = await ctx.request.get(url, { timeout: 30000 });
    if (!r.ok()) return false;
    fs.writeFileSync(file, await r.body()); return true;
  } catch { return false; }
}
// pull numbers like "20+ years", "750+ expeditions", "25,000+ patients", "40%"
function numbers(text) {
  const out = [], seen = new Set();
  const re = /(\d[\d,.]*)\s*(\+|%|X|x|k\+?|K\+?)?\s+([A-Za-z][A-Za-z &-]{2,28})/g; let m;
  while ((m = re.exec(text))) {
    const raw = m[1].replace(/,/g, ''); if (!m[2] && +raw < 10) continue;
    if (/^(19|20)\d\d$/.test(raw) && !m[2]) continue; // years like 2014 handled below
    const label = m[3].trim().split(/\s+/).slice(0, 3).join(' ');
    const key = raw + (m[2] || '') + label.toLowerCase(); if (seen.has(key)) continue; seen.add(key);
    out.push({ n: +raw, suffix: (m[2] || '').toUpperCase().replace('K+', 'K+'), label, ctx: text.slice(Math.max(0, m.index - 50), m.index + 70).replace(/\s+/g, ' ') });
  }
  const since = text.match(/(since|established|est\.?|founded in)\s+((19|20)\d\d)/i);
  if (since) out.unshift({ n: +since[2], suffix: '', label: 'since', ctx: since[0] });
  return out.slice(0, 24);
}
// split the case-study text into Challenge / What we did / Impact style sections by heading words
function sections(text) {
  const lines = text.split('\n').map(s => s.trim()).filter(Boolean);
  // ioceane.com layout: "Project Overview" paragraph, then numbered chapters "01" / title / Challenge / iOceane Approach / Impact
  const ov = lines.indexOf('Project Overview');
  const chapters = []; let cur = null, part = null;
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    if (/^\d{2}$/.test(l) && lines[i + 1] && lines[i + 1].length < 50) { cur = { title: lines[i + 1], challenge: '', approach: [], impact: [] }; chapters.push(cur); part = null; i++; continue; }
    if (!cur) continue;
    if (/^challenge$/i.test(l)) { part = 'challenge'; continue; }
    if (/approach|what we did/i.test(l) && l.length < 30) { part = 'approach'; continue; }
    if (/^(impact|results?|outcome)$/i.test(l)) { part = 'impact'; continue; }
    if (l === '•' || !part) continue;
    if (/^(next|previous|back to|let's|get in touch|ready to)/i.test(l)) { cur = null; continue; }
    if (part === 'challenge') cur.challenge += (cur.challenge ? ' ' : '') + l; else if (cur[part].length < 8) cur[part].push(l);
  }
  if (chapters.length) {
    return { overview: ov >= 0 ? lines[ov + 1] : '', subtitle: lines[lines.findIndex(x => / x iOceane$/i.test(x)) + 1] || '',
      chapters, challenge: chapters.map(c => c.challenge).filter(Boolean), solution: chapters.map(c => c.title), impact: chapters.flatMap(c => c.impact) };
  }
  const keys = { challenge: /challenge|problem|situation|brief/i, solution: /what we did|solution|approach|our work|services|scope|strategy/i, impact: /impact|result|outcome/i };
  const out = { challenge: [], solution: [], impact: [] }; cur = null;
  for (const l of lines) {
    const k = Object.keys(keys).find(k => l.length < 40 && keys[k].test(l));
    if (k) { cur = k; continue; }
    if (cur && l.length > 2 && out[cur].length < 14) out[cur].push(l);
  }
  return out;
}

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ userAgent: UA });
  const p = await ctx.newPage({ viewport: { width: 1440, height: 900 } });
  const csUrl = /^https?:/.test(slug) ? slug : `https://ioceane.com/case-studies/${slug}`;
  await p.goto(csUrl, { waitUntil: 'networkidle', timeout: 60000 }).catch(e => console.log('nav', e.message));
  await scroll(p);
  const csText = await p.evaluate(() => document.body.innerText);
  fs.writeFileSync(path.join(R, 'cs.txt'), csText);
  await p.screenshot({ path: path.join(R, 'cs_full.png'), fullPage: true });
  const title = (await p.evaluate(() => (document.querySelector('h1') || {}).innerText || document.title)).trim();
  // client site: explicit arg, else the first external link on the case-study page
  let clientUrl = clientArg;
  if (!clientUrl) {
    clientUrl = await p.evaluate(() => {
      const bad = /ioceane|facebook|instagram|linkedin|twitter|x\.com|youtube|wa\.me|whatsapp|google|behance|mailto|tel:/i;
      const a = [...document.querySelectorAll('main a[href^="http"], article a[href^="http"], a[href^="http"]')].map(a => a.href).find(h => !bad.test(h));
      return a || '';
    });
  }
  const csImgs = await p.evaluate(() => [...document.images].filter(i => i.naturalWidth >= 700).map(i => i.currentSrc));
  const info = { slug, case_study_url: csUrl, title, client_url: clientUrl || null, sections: sections(csText), cs_numbers: numbers(csText), client_numbers: [], photos: [], logo: null, cs_images: csImgs.slice(0, 8) };

  if (clientUrl) {
    for (const [suffix, vp] of [['desk', { width: 1440, height: 900 }], ['mob', { width: 390, height: 844 }]]) {
      const vctx = await b.newContext({ userAgent: suffix === 'mob' ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' : UA, viewport: vp, deviceScaleFactor: suffix === 'desk' ? 1.5 : 2.5, isMobile: suffix === 'mob', hasTouch: suffix === 'mob' });
      const q = await vctx.newPage();
      await q.goto(clientUrl, { waitUntil: 'networkidle', timeout: 60000 }).catch(e => console.log('client nav', e.message));
      await q.waitForTimeout(2000); await scroll(q);
      // hide cookie bars / chat widgets that ruin screenshots
      await q.addStyleTag({ content: '[id*=cookie],[class*=cookie],[class*=Cookie],[id*=consent],[class*=consent],iframe[src*=chat],#launcher{display:none!important}' }).catch(() => {});
      await q.screenshot({ path: path.join(R, `client_${suffix}_top.png`) });
      await q.screenshot({ path: path.join(R, `client_${suffix}_full.png`), fullPage: true }).catch(() => {});
      if (suffix === 'desk') {
        const t = await q.evaluate(() => document.body.innerText); fs.writeFileSync(path.join(R, 'client.txt'), t);
        info.client_numbers = numbers(t);
        info.client_title = await q.title();
        const style = await q.evaluate(() => {
          const pick = el => el ? getComputedStyle(el) : null;
          // normalise any CSS colour (oklch, hsl, named…) to "r,g,b,a" by painting it on a canvas
          const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d');
          const rgb = c => { if (!c) return null; cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); return [...cx.getImageData(0, 0, 1, 1).data].join(','); };
          const h = pick(document.querySelector('h1,h2')), body = pick(document.body), main = pick(document.querySelector('main') || document.body);
          const btns = [...document.querySelectorAll('a[class*=btn],button,[class*=button],a[class*=cta]')].map(e => getComputedStyle(e).backgroundColor).filter(c => !/rgba\(0, 0, 0, 0\)|transparent/.test(c));
          let bg = body.backgroundColor; if (/rgba\(0, 0, 0, 0\)|transparent/.test(bg)) bg = main.backgroundColor;
          if (/rgba\(0, 0, 0, 0\)|transparent/.test(bg)) bg = getComputedStyle(document.documentElement).backgroundColor;
          return { heading_font: h && h.fontFamily, body_font: body && body.fontFamily, heading_rgb: h && rgb(h.color), body_bg_rgb: rgb(bg), button_rgb: btns[0] ? rgb(btns[0]) : null };
        });
        info.client_style = style;
        const imgs = await q.evaluate(() => [...document.images].map(i => ({ src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt || '', cls: (i.className || '') + ' ' + (i.id || ''), logo: /logo/i.test((i.currentSrc || '') + i.alt + i.className + i.id + ((i.closest('a') || {}).className || '')), top: i.getBoundingClientRect().top + scrollY, home: !!i.closest('header, nav, a[href="/"], a[href$="://' + location.host + '/"]') })));
        const bg = await q.evaluate(() => [...document.querySelectorAll('*')].map(e => getComputedStyle(e).backgroundImage).filter(s => s.startsWith('url(')).map(s => s.slice(5, -2)));
        // logo: prefer svg/png in header with "logo"
        let logos = imgs.filter(i => i.logo).sort((a, b) => (/\.svg/i.test(b.src) - /\.svg/i.test(a.src)) || (b.w - a.w));
        if (!logos.length) logos = imgs.filter(i => i.w >= 60 && i.top < 260).sort((a, b) => b.home - a.home);   // header image as the logo
        if (logos[0]) {
          const ext = (logos[0].src.match(/\.(svg|png|webp|jpe?g)/i) || ['.png'])[0].toLowerCase();
          if (await fetchTo(ctx, logos[0].src, path.join(R, 'logo_src' + ext))) info.logo = 'logo_src' + ext;
        }
        // photos: big, non-logo, unique; biggest first
        const seen = new Set(); let k = 0;
        const cands = imgs.filter(i => !i.logo && i.w >= 700).sort((a, b) => b.w * b.h - a.w * a.h).map(i => i.src).concat(bg.filter(u => /\.(jpe?g|webp|png)/i.test(u)));
        for (const src of cands) {
          if (!src || seen.has(src) || src.startsWith('data:') || k >= 14) continue; seen.add(src);
          const ext = (src.match(/\.(png|webp|jpe?g)/i) || ['.jpg'])[0].toLowerCase();
          const f = path.join(R, 'photos', String(k).padStart(2, '0') + ext);
          if (await fetchTo(ctx, src, f)) { info.photos.push('photos/' + path.basename(f)); k++; }
        }
      }
      await vctx.close();
    }
  }
  fs.writeFileSync(path.join(R, 'research.json'), JSON.stringify(info, null, 1));
  console.log('TITLE', title); console.log('CLIENT', clientUrl || '(none found — pass --client-url)');
  console.log('photos', info.photos.length, 'logo', info.logo, 'numbers', info.client_numbers.length + info.cs_numbers.length);
  await b.close();
})();
