"""Production (after Gate 1): reel.json -> voiceover -> music + sfx -> overlay -> preview -> frames -> final MP4 + QC + caption.
Usage: python build.py <workdir> [--preview-only] [--reuse-audio] [--fps 30] [--out DIR]
"""
import argparse, json, os, re, shutil, subprocess, sys, glob, urllib.request
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser(); ap.add_argument('work'); ap.add_argument('--preview-only', action='store_true')
ap.add_argument('--reuse-audio', action='store_true'); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--out')
a = ap.parse_args()
W = os.path.abspath(a.work); LIB = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(LIB)
PY = sys.executable
reel = json.load(open(f'{W}/reel.json')); prep = json.load(open(f'{W}/assets/prep.json'))
AU = f'{W}/audio'; OV = f'{W}/overlay'; os.makedirs(AU, exist_ok=True)
run = lambda *c, **k: subprocess.run([str(x) for x in c], check=True, **k)
pal = {**(prep.get('palette') or {}), **(reel.get('palette') or {})}
lines = reel['lines']

# ---------------- 1. voiceover (Kokoro, offline) + Whisper word timings ----------------
if not (a.reuse_audio and os.path.exists(f'{AU}/words.json')):
    json.dump([[l['vo'], l.get('pause', 0.3)] for l in lines], open(f'{AU}/script_lines.json', 'w'))
    run(PY, f'{LIB}/voiceover.py', f'{AU}/script_lines.json', AU, '--voice', reel.get('voice', 'am_michael'), '--speed', reel.get('speed', 1.1), '--pronounce', json.dumps(reel.get('pronounce', {})))
marks = json.load(open(f'{AU}/lines.json')); words = json.load(open(f'{AU}/words.json'))
vo_end = marks[-1]['end']
if vo_end > 40: print(f'!! VO is {vo_end:.1f}s — over 40 s. Cut words or raise "speed" (max 1.15) in reel.json.')

# ---------------- 2. timeline: one scene per line, + end card ----------------
def screen_text(l):  # on-screen words: the "text" field, else the VO with the brand spelled properly
    return (l.get('text') or l['vo']).replace('Eye-Ocean', 'iOceane').replace('Eye Ocean', 'iOceane')
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
scenes = []; photo_i = 0
for i, (l, m) in enumerate(zip(lines, marks)):
    t0 = 0.0 if i == 0 else max(0.0, m['start'] - 0.12)
    t1 = marks[i + 1]['start'] if i + 1 < len(marks) else vo_end + .4
    toks = screen_text(l).split()
    ws = [w for w in words if m['start'] - .15 <= w['s'] < m['end'] + .05]
    acc = {norm(x) for x in l.get('accent', [])}
    if not acc and l['type'] in ('hook', 'line', 'challenge', 'cta') and toks: acc = {norm(toks[-1])}  # accent the last word
    out = []
    for j, tk in enumerate(toks):
        if ws: t = ws[min(len(ws) - 1, round(j * len(ws) / len(toks)))]['s']   # proportional alignment to Whisper words
        else: t = m['start'] + (m['end'] - m['start']) * .8 * j / max(1, len(toks))
        t = m['start'] + (t - m['start']) * .72   # reveal runs ahead of the voice so each line is fully on screen before the cut
        out.append({'w': tk, 't': round(max(t0 + .05, t - .06), 3), 'acc': norm(tk) in acc})
    n = len(toks); size = 132 if n <= 4 else 112 if n <= 7 else 92 if n <= 11 else 78
    if l['type'] == 'chapter': size = min(size, 84)
    sc = {k: v for k, v in l.items() if k not in ('vo', 'pause', 'text', 'accent')}
    sc.update({'t0': round(t0, 3), 'words': out, 'size': l.get('size', size), 'photo': l.get('photo', photo_i)})
    if l['world'] != 'io' and l['type'] != 'chapter': photo_i += 1
    scenes.append(sc)
if scenes[-1]['type'] == 'end':   # an iOceane sign-off line voiced over the end card
    tag = re.sub(r'^\s*iOceane[.,:!]?\s*', '', screen_text(lines[-1])).strip()
    scenes[-1].update({'words': [], 'world': 'both', 'photo': photo_i, 'tagline': lines[-1].get('tagline', tag)})
    end_t0 = scenes[-1]['t0']; DUR = round(max(end_t0 + 3.4, vo_end + 1.6), 2)
else:
    end_t0 = round(vo_end + .4, 2); DUR = round(end_t0 + 3.4, 2)
    scenes.append({'type': 'end', 'world': 'both', 't0': end_t0, 'words': [], 'photo': photo_i})

# ---------------- 3. music bed + sound design ----------------
def first(tp, d): return next((s['t0'] for s in scenes if s['type'] == tp), d)
hook_end = first('challenge', scenes[1]['t0'] if len(scenes) > 2 else 3)
drop_end = first('chapter', hook_end + 2.5)
main_end = first('cta', end_t0 - 3)
cut = next((s['t0'] for s in scenes if not s.get('full')), 0) if scenes[0].get('full') else 0   # the slash cuts in after the cold open
if not (a.reuse_audio and os.path.exists(f'{AU}/music.wav')):
    run(PY, f'{LIB}/music.py', f'{AU}/music_bed.wav', '--dur', DUR, '--hook-end', hook_end, '--drop-end', drop_end,
        '--main-end', main_end, '--hats', round((drop_end + main_end) / 2, 2), '--impacts', ','.join(str(v) for v in sorted({0.1, hook_end, drop_end, end_t0 + .2} | ({cut} if cut else set()))), '--bpm', reel.get('music_bpm', 96))
    x, sr = sf.read(f'{AU}/music_bed.wav'); rng = np.random.default_rng(3); n = len(x)
    from scipy.signal import butter, sosfilt
    def whoosh(at, amp=.12, L=.55):
        i0 = int(max(0, at - L * .7) * sr); k = min(int(L * sr), n - i0)
        if k <= 0: return
        tt = np.linspace(0, 1, k); env = np.sin(np.pi * tt) ** 2
        noise = sosfilt(butter(2, [300, 6000], 'band', fs=sr, output='sos'), rng.standard_normal(k)) * env * amp
        x[i0:i0 + k] += np.stack([noise * (1 - tt * .6), noise * (.4 + tt * .6)], 1)
    def tick(at, amp=.05):
        i0 = int(at * sr); k = min(int(.025 * sr), n - i0)
        if k > 0: x[i0:i0 + k] += (rng.standard_normal(k) * np.exp(-np.arange(k) / sr * 260) * amp)[:, None]
    def hiss(t0, t1, amp=.035):   # steam / sizzle bed under the food shots
        i0, i1 = int(t0 * sr), min(n, int(t1 * sr)); k = i1 - i0
        if k <= 0: return
        tt = np.arange(k) / sr; env = np.clip(tt / .4, 0, 1) * np.clip((k / sr - tt) / .4, 0, 1) * (.75 + .25 * np.sin(tt * 2.3))
        cr = (rng.random(k) > .9985) * rng.random(k) * 3                      # tiny crackles
        sig = sosfilt(butter(2, [2500, 9000], 'band', fs=sr, output='sos'), rng.standard_normal(k) + cr) * env * amp
        x[i0:i1] += np.stack([sig, np.roll(sig, 90)], 1)
    steam_ph = {int(k) for k in (reel.get('steam') or {})}
    for i, s in enumerate(scenes[:-1]):
        if s['world'] != 'io' and s.get('photo', -1) % max(1, len(prep.get('photos', []))) in steam_ph: hiss(s['t0'], scenes[i + 1]['t0'])
    if cut:   # sub drop where the slash cuts in
        i0 = int(cut * sr); k = min(int(1.8 * sr), n - i0); tt = np.arange(k) / sr
        x[i0:i0 + k] += (np.sin(2 * np.pi * (32 + 50 * np.exp(-tt * 6)) * tt) * np.exp(-tt * 2.5) * .5)[:, None]
    prev = None
    for s in scenes:
        if s['world'] != prev: whoosh(s['t0'])          # the seam moves: whoosh
        prev = s['world']
        if s['type'] in ('hook', 'line', 'challenge', 'chapter', 'cta'):
            for w in s['words']: tick(w['t'], .03)      # soft type ticks on each word reveal
    x /= max(1, np.abs(x).max() / .95); sf.write(f'{AU}/music.wav', x, sr)

# ---------------- 4. overlay folder ----------------
if os.path.exists(OV): shutil.rmtree(OV)
shutil.copytree(f'{LIB}/template', OV)
shutil.copy(f'{ROOT}/assets/ioceane_logo_white_trim.png', f'{OV}/io_logo.png')
if reel.get('cinematic') and not os.path.exists(f'{W}/assets/depth.json'): run(PY, f'{LIB}/depth.py', W)
depth = json.load(open(f'{W}/assets/depth.json')) if reel.get('cinematic') and os.path.exists(f'{W}/assets/depth.json') else {}
for f in [v for d in depth.values() for v in d.values()] + prep.get('photos', []) + prep.get('extra', []) + list(prep.get('shots', {}).values()) + ([prep['client_logo']] if prep.get('client_logo') else []):
    os.makedirs(os.path.dirname(f'{OV}/{f}'), exist_ok=True); shutil.copy(f'{W}/assets/{f}', f'{OV}/{f}')
# equal visual size for the two logos: match area, cap width/height
lw, lh = prep.get('client_logo_size') or (400, 200); asp = lw / lh
io_h = 110; io_w = io_h * 3.6  # iOceane wordmark aspect ~3.6
target_area = io_w * io_h
ch = min(230, max(90, (target_area / asp) ** .5)); cw = ch * asp
if asp < 1.4: ch = 300; cw = ch * asp   # square / stacked marks need more height to look as big as a wordmark
if cw > 430: cw = 430; ch = cw / asp
data = {**reel, 'depth': depth, 'palette': pal, 'client_font': reel.get('client_font') or prep.get('client_font') or 'Playfair Display',
        'scenes': scenes, 'photos': prep.get('photos', []), 'shots': prep.get('shots', {}),
        'client_logo': prep.get('client_logo') or 'io_logo.png', 'client_logo_dark': prep.get('client_logo_dark', False),
        'client_logo_pill_h': round(min(46, 300 / asp) if asp > 1.4 else 74), 'lockup_style': f'width:{round(cw)}px;height:{round(ch)}px;object-fit:contain',
        'io_lockup_h': io_h, 'duration': DUR}
data.pop('lines', None); data.pop('caption', None)
open(f'{OV}/reel_data.js', 'w').write('window.REEL=' + json.dumps(data, ensure_ascii=False) + ';')

# fonts: download Google Fonts CSS + woff2 locally so rendering never depends on the network
fams = [data['client_font'], 'Sora', 'Inter Tight', 'JetBrains Mono']
cssall = ''
for fam in fams:
    url = 'https://fonts.googleapis.com/css2?family=' + fam.replace(' ', '+') + ':ital,wght@0,400;0,500;0,700;0,800;1,400;1,700&display=block'
    try:
        css = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 Chrome/130 Safari/537.36'}), timeout=20).read().decode()
    except Exception:
        try: css = urllib.request.urlopen(urllib.request.Request(url.replace(':ital,wght@0,400;0,500;0,700;0,800;1,400;1,700', ':wght@400;700'), headers={'User-Agent': 'Mozilla/5.0 Chrome/130'}), timeout=20).read().decode()
        except Exception as e: print('font fetch failed', fam, e); continue
    for k, u in enumerate(sorted(set(re.findall(r'url\((https://[^)]+)\)', css)))):
        fn = f'f_{re.sub("[^a-z]", "", fam.lower())}_{k}.woff2'
        if not os.path.exists(f'{OV}/{fn}'): open(f'{OV}/{fn}', 'wb').write(urllib.request.urlopen(u, timeout=30).read())
        css = css.replace(u, fn)
    cssall += css
open(f'{OV}/fonts.css', 'w').write(cssall)

# ---------------- 5. preview key frames ----------------
pts = [round(min(s['t0'] + .8 * ((scenes[i + 1]['t0'] if i + 1 < len(scenes) else DUR) - s['t0']), DUR - .1), 2) for i, s in enumerate(scenes)]
PV = f'{W}/preview'; shutil.rmtree(PV, ignore_errors=True)
run('node', f'{LIB}/render.js', f'{OV}/index.html', PV, 'preview', ','.join(map(str, pts)))
cols = min(6, len(pts))
run('ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{PV}/p_*.jpg', '-vf', f'scale=270:-1,tile={cols}x{-(-len(pts) // cols)}', f'{W}/preview_sheet.jpg')
print('preview sheet:', f'{W}/preview_sheet.jpg', '| duration', DUR, 's')
if a.preview_only: sys.exit(0)

# ---------------- 6. render all frames (4 browsers) + finish ----------------
FR = f'{W}/frames'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
N = int(round(DUR * a.fps)); P = max(1, min(6, os.cpu_count() or 4)); q = -(-N // P)
procs = [subprocess.Popen(['node', f'{LIB}/render.js', f'{OV}/index.html', FR, 'frames', str(i * q), str(min(N, (i + 1) * q)), str(a.fps)]) for i in range(P)]
if any(p.wait() for p in procs): sys.exit('frame render failed')
print('frames', len(glob.glob(f'{FR}/*.jpg')), '/', N)
outdir = a.out or f'{ROOT}/output'; os.makedirs(outdir, exist_ok=True)
safe = re.sub(r'[^A-Za-z0-9]+', '', reel['client'].title())
OUT = f'{outdir}/iOceane_x_{safe}_Case_Study_Reel.mp4'
run('bash', f'{LIB}/finish.sh', FR, f'{AU}/vo_clean.wav', f'{AU}/music.wav', OUT, DUR, a.fps)

# ---------------- 7. caption + confirm list + registry ----------------
c = reel['caption']; emo = ['🎯', '💻', '🔎', '📈']
cap = f"""{c['hook']} ✨

{reel['client']}{': ' + c['client_facts'] if c.get('client_facts') else ''}. {c['problem']}

What we did 👇
""" + '\n'.join(f'{emo[i % 4]} {s}' for i, s in enumerate(c['steps'])) + f"""

{c['payoff']}

{c['question']} Comment "{reel['keyword']}" 💬
🌐 ioceane.com | 📲 WhatsApp {reel['whatsapp']}

iOceane — Strategy · Content · Ads · Websites
150+ projects | 120+ clients | 15+ years

#iOceane #CaseStudy {' '.join(c.get('tags') or [])} #BangaloreAgency #DigitalMarketingAgency
"""
open(OUT[:-4] + '_caption.md', 'w').write(cap)
vo_script = '\n'.join(f"{m['start']:5.1f}s  {m['text']}" for m in marks)
open(OUT[:-4] + '_notes.md', 'w').write(
    f"# {reel['client']} × iOceane\n\nConcept: {reel['concept']}\nLayout: {reel['layout']} (50/50) · Keyword: {reel['keyword']} · {DUR}s\n"
    f"Client colours: {pal} · Client font: {data['client_font']} · iOceane: #14181F, #009CFC→#00FCA8, Sora\n"
    f"Voice: Kokoro {reel.get('voice')} (offline) · Music: original synthesised bed + whooshes/ticks\n\n## VO\n```\n{vo_script}\n```\n\n"
    "## Confirm before posting\n" + '\n'.join('- ' + x for x in reel['confirm']) + '\n')
reg_f = f'{ROOT}/registry.json'; reg = json.load(open(reg_f))
reg['reels'] = [r for r in reg['reels'] if r.get('slug') != reel['slug']] + [{'slug': reel['slug'], 'client': reel['client'], 'keyword': reel['keyword'], 'layout': reel['layout'], 'concept': reel['concept']}]
json.dump(reg, open(reg_f, 'w'), indent=1, ensure_ascii=False)
print('\nDONE', OUT, '\n', OUT[:-4] + '_qc.jpg', '\n', OUT[:-4] + '_caption.md')
