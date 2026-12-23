// Drives the replica UI pages with Playwright and records a list of visual
// events (screenshots, cursor moves, clicks, zooms) for each scene.
// Usage: node capture.mjs <plan.json> <outdir>
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch { pw = require('/opt/node-tools/node_modules/playwright'); }

const [planPath, outDir] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const uiDir = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../ui');
fs.mkdirSync(outDir, { recursive: true });

const browser = await pw.chromium.launch();
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.2 });
page.on('pageerror', e => console.error('PAGE ERROR:', e.message));
page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE:', m.text()); });

let n = 0;
let onSlide = false;
async function shot() {
  const p = path.join(outDir, `f${String(n++).padStart(5, '0')}.png`);
  await page.waitForTimeout(30);
  await page.screenshot({ path: p });
  return p;
}
function push(ev, o) {
  if (o.img) o.slide = onSlide;
  ev.push(o);
}
async function box(sel) {
  const el = await page.$(sel);
  if (!el) throw new Error(`selector not found: ${sel}`);
  await el.scrollIntoViewIfNeeded();
  const b = await el.boundingBox();
  if (!b) throw new Error(`no box (hidden?): ${sel}`);
  return [b.x * K, b.y * K, b.width * K, b.height * K];
}
const K = 1.2;
const center = b => [b[0] + b[2] / 2, b[1] + b[3] / 2];

const out = [];
for (const [si, scene] of plan.scenes.entries()) {
  const ev = [];
  for (const a of scene.actions) {
    try {
      switch (a.a) {
        case 'page':
          onSlide = a.url.startsWith('slides');
          await page.goto('file://' + path.join(uiDir, a.url));
          await page.evaluate(() => document.fonts.ready);
          if (a.js) await page.evaluate(a.js);
          push(ev, { e: 'cut', img: await shot(), fade: a.fade ?? 0.4 });
          break;
        case 'js':
          await page.evaluate(a.code);
          await page.waitForTimeout(60);
          push(ev, { e: 'cut', img: await shot(), fade: a.fade ?? 0 });
          break;
        case 'hover': {
          const b = await box(a.sel);
          ev.push({ e: 'move', to: center(b) });
          await page.hover(a.sel);
          push(ev, { e: 'cut', img: await shot(), fade: 0 });
          break;
        }
        case 'click': {
          const b = await box(a.sel);
          const c = a.at ? [b[0] + a.at[0], b[1] + a.at[1]] : center(b);
          push(ev, { e: 'cut', img: await shot(), fade: 0 });
          ev.push({ e: 'move', to: c });
          ev.push({ e: 'click', at: c });
          if (a.js) await page.evaluate(a.js);
          else await page.click(a.sel, { force: true });
          await page.mouse.move(c[0] / K, c[1] / K);
          await page.waitForTimeout(80);
          push(ev, { e: 'cut', img: await shot(), fade: 0 });
          break;
        }
        case 'type': {
          const b = await box(a.sel);
          const c = [b[0] + Math.min(40, b[2] / 2), b[1] + b[3] / 2];
          ev.push({ e: 'move', to: c });
          ev.push({ e: 'click', at: c });
          await page.evaluate(([s, clear]) => {
            const el = document.querySelector(s); el.focus();
            if (clear) { el.value = ''; el.dispatchEvent(new Event('input', { bubbles: true })); }
          }, [a.sel, a.clear !== false]);
          const text = a.text;
          const k = Math.max(1, Math.min(12, Math.ceil(text.length / 3)));
          const total = Math.min(2.4, Math.max(0.6, text.length * 0.055));
          const start = await page.evaluate(s => document.querySelector(s).value, a.sel);
          for (let i = 1; i <= k; i++) {
            const part = text.slice(0, Math.round(text.length * i / k));
            await page.evaluate(([s, v]) => {
              const el = document.querySelector(s); el.value = v;
              el.dispatchEvent(new Event('input', { bubbles: true }));
            }, [a.sel, start + part]);
            push(ev, { e: 'frame', img: await shot(), d: total / k });
          }
          if (a.blur !== false) {
            await page.evaluate(s => { const el = document.querySelector(s); el.dispatchEvent(new Event('change', { bubbles: true })); el.blur(); }, a.sel);
            push(ev, { e: 'cut', img: await shot(), fade: 0 });
          }
          break;
        }
        case 'zoom': {
          const b = a.sel ? await box(a.sel) : a.box;
          push(ev, { e: 'cut', img: await shot(), fade: 0 });
          ev.push({ e: 'zoom', box: b, pad: a.pad ?? 60, max: a.max ?? 2.2 });
          break;
        }
        case 'unzoom':
          ev.push({ e: 'unzoom' });
          break;
        case 'mark': {
          const sels = Array.isArray(a.sel) ? a.sel : [a.sel];
          push(ev, { e: 'cut', img: await shot(), fade: 0 });
          for (const s of sels) ev.push({ e: 'mark', box: await box(s), color: a.color || 'y' });
          break;
        }
        case 'unmark':
          ev.push({ e: 'unmark' });
          break;
        case 'scroll': {
          // Smoothly scroll container so target is at the top (offset).
          const steps = 9;
          const [from, to] = await page.evaluate(([cs, ts, off]) => {
            const c = document.querySelector(cs);
            const t = ts ? document.querySelector(ts) : null;
            let dest = t ? c.scrollTop + t.getBoundingClientRect().top - c.getBoundingClientRect().top - off : 0;
            dest = Math.max(0, Math.min(dest, c.scrollHeight - c.clientHeight));
            return [c.scrollTop, dest];
          }, [a.cont, a.sel || null, a.off ?? 16]);
          if (Math.abs(to - from) < 2) break;
          for (let i = 1; i <= steps; i++) {
            const p = i / steps, e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
            await page.evaluate(([cs, v]) => { document.querySelector(cs).scrollTop = v; }, [a.cont, from + (to - from) * e]);
            push(ev, { e: 'frame', img: await shot(), d: 0.055 });
          }
          break;
        }
        case 'pause':
          ev.push({ e: 'pause', d: a.t });
          break;
        default:
          throw new Error('unknown action ' + a.a);
      }
    } catch (err) {
      console.error(`Scene ${si} (${scene.label || ''}) action ${JSON.stringify(a)}: ${err.message}`);
      process.exitCode = 1;
    }
  }
  out.push(ev);
  process.stdout.write(`\rscene ${si + 1}/${plan.scenes.length}  shots ${n}   `);
}
fs.writeFileSync(path.join(outDir, 'events.json'), JSON.stringify(out));
console.log('\ndone');
await browser.close();
