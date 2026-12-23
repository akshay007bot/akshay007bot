"""Prepare client assets after research: logo (trimmed PNG + darkness), best photos, screenshots, palette, font.
Usage: python prep.py <workdir>      -> <workdir>/assets/*  and  <workdir>/assets/prep.json
"""
import json, os, subprocess, sys, colorsys, urllib.request, re
import numpy as np
from PIL import Image, ImageFilter

WORK = sys.argv[1]; R = f'{WORK}/research'; A = f'{WORK}/assets'; os.makedirs(A, exist_ok=True)
LIB = os.path.dirname(os.path.abspath(__file__))
info = json.load(open(f'{R}/research.json'))
out = {}

def lum(rgb): r, g, b = [c / 255 for c in rgb]; return 0.2126 * r + 0.7152 * g + 0.0722 * b
def hexc(rgb): return '#%02X%02X%02X' % tuple(int(c) for c in rgb[:3])

# ---- logo ----
logo_src = info.get('logo') and f"{R}/{info['logo']}"
if logo_src and os.path.exists(logo_src):
    subprocess.run(['node', f'{LIB}/logo.js', logo_src, f'{A}/logo_raw.png'], check=True)
    im = Image.open(f'{A}/logo_raw.png').convert('RGBA')
    a = np.array(im)
    # if the logo has an opaque near-white background, knock it out
    if a[..., 3].min() > 200:
        rgb = a[..., :3].astype(int); corner = rgb[0, 0]
        mask = (np.abs(rgb - corner).sum(-1) < 40)
        a[mask, 3] = 0; im = Image.fromarray(a)
    bb = im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    im = im.crop(bb); im.save(f'{A}/client_logo.png')
    a = np.array(im); vis = a[..., 3] > 128
    pix = a[..., :3][vis]
    L = np.mean([lum(p) for p in pix[:: max(1, len(pix) // 4000)]]) if len(pix) else 1
    out['client_logo'] = 'client_logo.png'; out['client_logo_size'] = im.size
    out['client_logo_dark'] = bool(L < 0.45)     # dark-on-light logo -> put it on a cream chip over dark bgs
    # logo brand colour = most saturated common colour
    cols = {}
    for p in pix[:: max(1, len(pix) // 6000)]:
        h, l, s = colorsys.rgb_to_hls(*(p / 255))
        if s > 0.35 and 0.18 < l < 0.82: k = tuple((p // 24) * 24 + 12); cols[k] = cols.get(k, 0) + 1
    out['logo_color'] = hexc(max(cols, key=cols.get)) if cols else None
    if cols and sum(cols.values()) > 0.3 * len(pix[:: max(1, len(pix) // 6000)]): out['client_logo_dark'] = False  # a colourful logo (e.g. red) reads fine on dark
else:
    out['client_logo'] = None
    print('!! no client logo found: put a PNG/SVG at research/logo_src.png and re-run prep')

# ---- palette from the client's desktop screenshot ----
shot = f'{R}/client_desk_top.png'
if os.path.exists(shot):
    im = Image.open(shot).convert('RGB').resize((360, 225))
    q = im.quantize(colors=10, method=Image.Quantize.MEDIANCUT); pal = q.getpalette()[:30]; counts = sorted(q.getcolors(), reverse=True)
    cols = [(n, tuple(pal[i * 3:i * 3 + 3])) for n, i in counts]
    bg = cols[0][1]
    sat = [(n * (colorsys.rgb_to_hls(*(np.array(c) / 255))[2] ** 2), c) for n, c in cols if 0.15 < colorsys.rgb_to_hls(*(np.array(c) / 255))[1] < 0.85]
    acc = max(sat)[1] if sat else (0xB8, 0x86, 0x2B)
else:
    bg, acc = (244, 239, 230), (184, 134, 43)
st = info.get('client_style') or {}
def parse(c):
    try:
        v = [int(x) for x in c.split(',')]; return tuple(v[:3]) if v[3] > 200 else None
    except Exception: return None
if parse(st.get('body_bg_rgb') or ''): bg = parse(st['body_bg_rgb'])          # the site's real page colour beats the hero photo
accent = out.get('logo_color') or (hexc(parse(st['button_rgb'])) if parse(st.get('button_rgb') or '') else hexc(acc))
light = lum(bg) > 0.55
# keep the client world clearly distinct from iOceane's dark #14181F
if not light and lum(bg) < 0.12: bg = tuple(min(255, int(c * 0.6 + 40)) for c in bg)
out['palette'] = {'client_bg': hexc(bg), 'client_accent': accent, 'client_ink': '#151515' if light else '#FFFFFF', 'client_is_light': bool(light)}

# ---- font: client heading font if it is on Google Fonts, else a serif/sans fallback ----
ff = ((info.get('client_style') or {}).get('heading_font') or '').split(',')
fam = next((f.strip().strip('"\'') for f in ff if f.strip().strip('"\'') and f.strip().lower() not in ('serif', 'sans-serif', 'system-ui', '-apple-system', 'arial', 'helvetica')), '')
def gf_ok(name):
    try:
        urllib.request.urlopen(urllib.request.Request('https://fonts.googleapis.com/css2?family=' + name.replace(' ', '+') + ':wght@400;700', headers={'User-Agent': 'Mozilla/5.0'}), timeout=15); return True
    except Exception: return False
serif = any('serif' == f.strip() for f in ff) or re.search(r'playfair|garamond|serif|lora|cormorant|merri|didot|bodoni', fam, re.I)
out['client_font'] = fam if fam and gf_ok(fam) else ('Playfair Display' if serif else 'Manrope')

# ---- photos: big, not flat, not duplicates; save as 1600px JPEG ----
os.makedirs(f'{A}/photos', exist_ok=True); keep = []; sigs = []
for p in info.get('photos', []):
    try: im = Image.open(f'{R}/{p}').convert('RGB')
    except Exception: continue
    w, h = im.size
    if w < 700 or h < 400 or w / h > 3.2: continue
    g = np.array(im.convert('L').resize((64, 64)), dtype=float)
    if g.std() < 28: continue                                 # flat / mostly empty
    edges = np.array(im.convert('L').resize((256, 256)).filter(ImageFilter.FIND_EDGES), dtype=float).mean()
    sig = (g > g.mean()).flatten()
    if any((sig != s).mean() < 0.12 for s in sigs): continue  # near-duplicate
    sigs.append(sig)
    im.thumbnail((1600, 1600)); f = f'photos/{len(keep):02d}.jpg'; im.save(f'{A}/{f}', quality=90)
    keep.append((w * h * (1 + edges / 40), f))
out['photos'] = [f for _, f in sorted(keep, reverse=True)][:8]
if not out['photos'] and os.path.exists(shot):
    Image.open(shot).convert('RGB').save(f'{A}/photos/00.jpg', quality=90); out['photos'] = ['photos/00.jpg']

# ---- screenshots for device mockups (cap the full-page height) ----
for k, src, wmax, hmax in [('desk', 'client_desk_full.png', 1472, 9000), ('mob', 'client_mob_full.png', 834, 9000)]:
    f = f'{R}/{src}'
    if not os.path.exists(f): f = f'{R}/client_{k}_top.png'
    if os.path.exists(f):
        im = Image.open(f).convert('RGB'); im.thumbnail((wmax, 100000))
        im = im.crop((0, 0, im.width, min(im.height, hmax))); im.save(f'{A}/shot_{k}.jpg', quality=88)
out['shots'] = {'desk': 'shot_desk.jpg', 'mob': 'shot_mob.jpg'}
json.dump(out, open(f'{A}/prep.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
