"""VOM carousels C1 and C2: 4:5 slides, 1080x1350, built to the VOM brand book.

Black #000000 · off-black #0B0B0B · warm grey #8A8A8A · white. No accent colour.
Michroma (display, capitals, tracking +40..+120) · Inter (body) · JetBrains Mono (labels, capitals, tracking +200).
Logo: the exact website mark + VOM, white, only over the darkest part of the frame.

Usage: /opt/creator/venv/bin/python slides.py      -> out/C1/*.png, out/C2/*.png, out/contact_*.jpg
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REEL = os.path.join(HERE, '..', 'vom-reel')
OUT = os.path.join(HERE, 'out')
S = 2                                   # draw at 2x, downsample for crisp type
W, H = 1080 * S, 1350 * S
M = 72 * S                              # outer margin
WHITE, GREY, OFF = (255, 255, 255), (138, 138, 138), (11, 11, 11)

DISP = os.path.join(REEL, 'fonts', 'Michroma-Regular.ttf')
INTER_L = '/usr/share/fonts/opentype/inter/Inter-Light.otf'
INTER_R = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf'
MARK = Image.open(os.path.join(REEL, 'assets', 'vom_logo_white.png')).convert('RGBA')
F = lambda path, px: ImageFont.truetype(path, int(px * S))


# ------------------------------------------------------------------ type
def tw(s, font, tr):
    """width of a string with tracking tr (em)."""
    if not s: return 0
    sp = font.size * tr
    return sum(font.getlength(c) for c in s) + sp * (len(s) - 1)


def text(d, xy, s, font, fill=WHITE, tr=0.0, anchor='l'):
    x, y = xy; w = tw(s, font, tr)
    if anchor == 'c': x -= w / 2
    elif anchor == 'r': x -= w
    sp = font.size * tr
    for c in s:
        d.text((x, y), c, font=font, fill=fill)
        x += font.getlength(c) + sp
    return w


def wrap(s, font, maxw, tr=0.0):
    out, line = [], ''
    for word in s.split():
        t = (line + ' ' + word).strip()
        if tw(t, font, tr) <= maxw: line = t
        else: out.append(line); line = word
    out.append(line)
    return out


def para(d, xy, s, font, maxw, fill=WHITE, lh=1.4, tr=0.0, anchor='l'):
    x, y = xy
    for ln in wrap(s, font, maxw, tr):
        text(d, (x, y), ln, font, fill, tr, anchor); y += font.size * lh
    return y


# ------------------------------------------------------------------ brand
def lockup(img, x, y, mark_h, anchor='l', alpha=255):
    """Website lockup: mark + 'VOM' (Michroma, cap height 0.375 h, tracking 0.6 em, gap 0.61 h)."""
    m = MARK.resize((round(MARK.width * mark_h / MARK.height), mark_h), Image.LANCZOS)
    f = ImageFont.truetype(DISP, round(mark_h * 0.375 / 0.72))
    word_w = tw('VOM', f, 0.6); total = m.width + mark_h * 0.61 + word_w
    if anchor == 'c': x -= total / 2
    elif anchor == 'r': x -= total
    if alpha < 255: m.putalpha(m.getchannel('A').point(lambda a: a * alpha // 255))
    img.alpha_composite(m, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    asc = f.getbbox('V')
    cy = y + mark_h / 2 - (asc[1] + asc[3]) / 2
    text(d, (x + m.width + mark_h * 0.61, cy), 'VOM', f, (255, 255, 255, alpha), 0.6)
    return total


def chrome(img, exhibit, idx, n, series):
    """Labels every slide carries: exhibit (top left), logo (top right), footer rule + place + counter."""
    d = ImageDraw.Draw(img); mono = F(MONO, 17)
    text(d, (M, M + 4 * S), f'VOM · EXHIBIT {exhibit}', mono, WHITE, 0.2)
    lockup(img, W - M, M - 4 * S, 34 * S, anchor='r')
    fy = H - M - 10 * S
    d.line([(M, fy - 22 * S), (W - M, fy - 22 * S)], fill=(255, 255, 255, 70), width=S)
    text(d, (M, fy), 'PUNE · EST. 2006', mono, GREY, 0.2)
    text(d, (W - M, fy), f'{idx:02d} / {n:02d}', mono, GREY, 0.2, anchor='r')


# ------------------------------------------------------------------ imagery
def grade(arr, contrast=1.15, floor=0.0, gamma=1.0):
    """monochrome, gentle S-curve, true-black floor."""
    if arr.ndim == 3: arr = arr[..., :3] @ np.array([0.299, 0.587, 0.114])
    x = np.clip(arr, 0, 1) ** gamma
    x = 0.5 + (x - 0.5) * contrast
    x = np.clip(x, 0, 1); x = x * x * (3 - 2 * x) * 0.35 + x * 0.65      # soft S
    return np.clip(floor + x * (1 - floor), 0, 1)


def grain(a, amt=0.018, seed=3):
    r = np.random.default_rng(seed).normal(0, amt, a.shape)
    r = np.array(Image.fromarray(((r + 0.5) * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), float) / 255 - 0.5
    return np.clip(a + r, 0, 1)


def vignette(a, k=0.35):
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    r = np.sqrt(((xx - a.shape[1] / 2) / (a.shape[1] / 2)) ** 2 + ((yy - a.shape[0] / 2) / (a.shape[0] / 2)) ** 2)
    return a * (1 - k * np.clip(r - 0.55, 0, 1) ** 1.5)


def render_bg(name, ev=1.0, contrast=1.2):
    im = Image.open(os.path.join(HERE, 'renders', name + '.png'))
    a = np.array(im, dtype=np.float64) / (65535 if im.mode.startswith('I') or np.array(im).max() > 255 else 255)
    a = grade(a * ev, contrast)
    a = Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    a = np.array(a, float) / 255
    return vignette(grain(a, 0.02), 0.45)


def photo_bg(name, box_h, focus=(0.5, 0.5), ev=1.0, contrast=1.25):
    """client photo, cover-cropped to the top box_h px, graded monochrome."""
    im = Image.open(name if os.path.isabs(name) else os.path.join(REEL, 'photos', name)).convert('RGB')
    sc = max(W / im.width, box_h / im.height); im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    x0 = int((im.width - W) * focus[0]); y0 = int((im.height - box_h) * focus[1])
    a = np.array(im.crop((x0, y0, x0 + W, y0 + box_h)), float) / 255
    return grain(grade(a * ev, contrast, gamma=1.1), 0.02)


def canvas(gray=None):
    base = np.zeros((H, W)) if gray is None else gray
    return Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


def ramp(h, top, bottom):
    return np.linspace(top, bottom, h)[:, None]


def shade(a, y0, y1, a0, a1):
    """multiply rows y0..y1 from a0 to a1 (1 = untouched, 0 = black)."""
    a = a.copy(); a[y0:y1] *= ramp(y1 - y0, a0, a1); return a


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert('RGB').resize((W // S, H // S), Image.LANCZOS).save(path, quality=95)


# ------------------------------------------------------------------ C1
C1 = [
    ('belt', 'A', 'TIMING BELT,', 'CRACKED.', 'The interval was read in kilometres only.',
     'Belts age with time, too. If your engine has one, check both.'),
    ('pad', 'B', 'BRAKE PAD,', 'WORN TO THE PLATE.', 'The warning was turned down. The music was turned up.',
     'That squeal, or that dashboard light, is the wear indicator doing its job.'),
    ('wiper', 'C', 'WIPER BLADE,', 'SPLIT.', 'One Pune summer.', 'Replace before the monsoon. Not during it.'),
    ('battery', 'D', 'BATTERY TERMINAL,', 'CORRODED.', 'Years of short trips.', 'A slow start is a request, not a mood.'),
    ('tyre', 'E', 'TYRE,', 'SIDEWALL BULGE.', 'One pothole, taken fast.', 'A bulge means replace. Not “later”.'),
    ('cap', 'F', 'OIL FILLER CAP,', 'SLUDGED.', 'The wrong oil, for too long.',
     'The approval code on the can matters more than the brand on it.'),
]
SER1 = 'MUSEUM OF SMALL FAILURES · ROOM 01'


def placard(img, exh, l1, l2, cause, lesson):
    """white gallery placard, bottom left, black type."""
    d = ImageDraw.Draw(img)
    pw = 640 * S; px = M; pad = 34 * S
    mono = F(MONO, 16); disp = F(DISP, 30); body = F(INTER_R, 24); bodym = F(INTER_M, 24)
    inner = pw - 2 * pad
    lines_c = wrap(cause, body, inner - 0); lines_l = wrap(lesson, bodym, inner)
    ph = pad + 22 * S + 30 * S + 2 * disp.size * 1.3 + 50 * S + (28 * S + len(lines_c) * body.size * 1.42) + 22 * S + (28 * S + len(lines_l) * bodym.size * 1.42) + pad - 8 * S
    py = H - M - 60 * S - ph
    # soft shadow then the card
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([px + 8 * S, py + 14 * S, px + pw + 8 * S, py + ph + 14 * S], fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * S)))
    d.rectangle([px, py, px + pw, py + ph], fill=(244, 244, 242, 255))
    x, y = px + pad, py + pad
    text(d, (x, y), f'EXHIBIT {exh}', mono, (0, 0, 0), 0.2)
    text(d, (x + inner, y), 'ROOM 01', mono, GREY, 0.2, anchor='r')
    y += 22 * S + 30 * S
    text(d, (x, y), l1, disp, (0, 0, 0), 0.06); y += disp.size * 1.3
    text(d, (x, y), l2, disp, (0, 0, 0), 0.06); y += disp.size * 1.3 + 18 * S
    d.line([(x, y), (x + 56 * S, y)], fill=(0, 0, 0), width=2 * S); y += 32 * S
    text(d, (x, y), 'CAUSE', mono, (110, 110, 110), 0.2); y += 28 * S
    y = para(d, (x, y), cause, body, inner, (30, 30, 30), 1.42) + 22 * S
    text(d, (x, y), 'LESSON', mono, (110, 110, 110), 0.2); y += 28 * S
    para(d, (x, y), lesson, bodym, inner, (0, 0, 0), 1.42)


def top_dark(a, h=380):
    return shade(a, 0, h * S, 0.0, 1.0) * 0 + np.concatenate([a[:h * S] * ramp(h * S, 0.15, 1.0), a[h * S:]])


def c1():
    n = 8
    # 01 cover
    a = render_bg('cover', ev=1.15)
    a = np.concatenate([np.zeros((230 * S, W)), a[:H - 230 * S]])
    a = np.concatenate([a[:820 * S] * ramp(820 * S, 0.0, 1.0) ** 1.4, a[820 * S:]])
    a[-240 * S:] *= ramp(240 * S, 1.0, 0.12)
    img = canvas(a); d = ImageDraw.Draw(img)
    chrome(img, '002', 1, n, SER1)
    y = 210 * S
    text(d, (M, y), 'ROOM 01', F(MONO, 18), GREY, 0.2); y += 54 * S
    big = F(DISP, 68)
    for ln in ('THE MUSEUM', 'OF SMALL', 'FAILURES.'):
        text(d, (M - 4 * S, y), ln, big, WHITE, 0.06); y += big.size * 1.22
    y += 40 * S
    para(d, (M, y), 'Every exhibit here was once ignored.', F(INTER_L, 34), 900 * S, (215, 215, 215))
    text(d, (W - M, H - M - 92 * S), 'ENTER  →', F(MONO, 18), WHITE, 0.2, anchor='r')
    save(img, os.path.join(OUT, 'C1', '01_cover.png'))
    # 02-07 exhibits
    for i, (shot, exh, l1, l2, cause, lesson) in enumerate(C1):
        a = render_bg(shot, ev={'tyre': 1.45, 'battery': 1.3}.get(shot, 1.0))
        a = np.concatenate([a[:300 * S] * ramp(300 * S, 0.25, 1.0), a[300 * S:]])
        a[-520 * S:] *= ramp(520 * S, 1.0, 0.35)
        img = canvas(a); chrome(img, '002', i + 2, n, SER1)
        placard(img, exh, l1, l2, cause, lesson)
        save(img, os.path.join(OUT, 'C1', f'{i + 2:02d}_exhibit_{exh}_{shot}.png'))
    # 08 end
    a = photo_bg('workshop_service_bays.jpg', H, focus=(0.55, 0.5), ev=0.55)
    a = a * ramp(H, 0.55, 0.25) ** 1.0
    img = canvas(vignette(a, 0.6)); d = ImageDraw.Draw(img)
    chrome(img, '002', 8, n, SER1)
    y = 330 * S
    big = F(DISP, 50)
    for ln in ('DON’T LET', 'YOUR CAR BECOME', 'AN EXHIBIT.'):
        text(d, (W / 2, y), ln, big, WHITE, 0.06, anchor='c'); y += big.size * 1.3
    y += 36 * S
    y = para(d, (W / 2, y), 'Keep this. Check your car against Room 01.', F(INTER_L, 32), 860 * S, (220, 220, 220), anchor='c')
    y += 26 * S
    text(d, (W / 2, y), 'ROOM 02 OPENS 21 DECEMBER', F(MONO, 18), GREY, 0.2, anchor='c')
    end_block(img, 900 * S)
    save(img, os.path.join(OUT, 'C1', '08_end.png'))


def end_block(img, y):
    d = ImageDraw.Draw(img)
    lockup(img, W / 2, y, 88 * S, anchor='c')
    y += 88 * S + 34 * S
    text(d, (W / 2, y), 'VELOCITY OPTIMIZED MOTORSPORT', F(MONO, 16), (200, 200, 200), 0.3, anchor='c')
    y += 66 * S
    bw, bh = 640 * S, 74 * S
    d.rectangle([W / 2 - bw / 2, y, W / 2 + bw / 2, y + bh], outline=(255, 255, 255), width=2 * S)
    f = F(MONO, 18); bb = f.getbbox('R')
    text(d, (W / 2, y + bh / 2 - (bb[1] + bb[3]) / 2), 'REQUEST A CONSULTATION', f, WHITE, 0.25, anchor='c')
    text(d, (W / 2, y + bh + 26 * S), 'WHATSAPP · LINK IN BIO', F(MONO, 15), GREY, 0.25, anchor='c')


# ------------------------------------------------------------------ C2
C2 = [
    ('mercedes_engine_service.jpg', (0.5, 0.35), 'Will you diagnose before you quote?', 'A quote before a diagnosis is a guess.'),
    ('texa_diagnostic_scanner.jpg', (0.5, 0.5), 'Which diagnostic system will you use on my car?', 'Manufacturer-level tools see what generic scanners miss.'),
    ('brake_pad_sensor_check.jpg', (0.5, 0.45), 'Will I see photos of what you found?', 'Evidence beats adjectives.'),
    ('bmw_front_workshop.jpg', (0.5, 0.5), 'Will you tell me what my car does not need?', 'The most honest sentence in a workshop.'),
    ('valvetronic_engine.jpg', (0.5, 0.5), 'Are the parts genuine, and which oil approval will you use?', 'Your car’s maker already wrote the answer. Ask to see it matched.'),
    ('atelier_specialist_tools.jpg', (0.5, 0.55), 'Who will actually work on my car?', 'One accountable person beats a relay.'),
    ('brake_caliper_service.jpg', (0.5, 0.45), 'Can I have the old parts back?', 'A good workshop says yes before you ask.'),
]
SER2 = 'THE ATELIER · BEFORE YOU HAND OVER YOUR KEYS'


def c2():
    n = 9
    a = render_bg('key', ev=1.1)
    a = np.concatenate([a[:700 * S] * ramp(700 * S, 0.0, 1.0) ** 0.9, a[700 * S:]])
    img = canvas(a); d = ImageDraw.Draw(img)
    chrome(img, '003', 1, n, 'THE ATELIER')
    y = 250 * S
    text(d, (M, y), '7 QUESTIONS', F(MONO, 18), GREY, 0.2); y += 54 * S
    big = F(DISP, 64)
    for ln in ('BEFORE YOU', 'HAND OVER', 'YOUR KEYS.'):
        text(d, (M - 4 * S, y), ln, big, WHITE, 0.06); y += big.size * 1.22
    y += 40 * S
    para(d, (M, y), '7 questions to ask any workshop. Including us.', F(INTER_L, 34), 900 * S, (215, 215, 215))
    text(d, (W - M, H - M - 92 * S), 'SWIPE  →', F(MONO, 18), WHITE, 0.2, anchor='r')
    save(img, os.path.join(OUT, 'C2', '01_cover.png'))

    box_h = 700 * S
    for i, (ph, foc, q, ans) in enumerate(C2):
        top = photo_bg(ph, box_h, foc, ev=0.85)
        top[:440 * S] *= ramp(440 * S, 0.0, 1.0) ** 1.6          # darkest band under the labels and logo
        top = top * ramp(box_h, 1.0, 0.0) ** 0.9                  # dissolve into black
        a = np.zeros((H, W)); a[:box_h] = top
        img = canvas(a); d = ImageDraw.Draw(img)
        chrome(img, '003', i + 2, n, 'THE ATELIER')
        num = F(DISP, 250); lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        text(ImageDraw.Draw(lay), (M - 10 * S, 470 * S), f'{i + 1:02d}', num, (255, 255, 255, 255), 0.02)
        lay.putalpha(lay.getchannel('A').point(lambda v: v * 34 // 100)); img.alpha_composite(lay)
        y = 790 * S
        text(d, (M, y), f'QUESTION {i + 1:02d} / 07', F(MONO, 17), GREY, 0.2); y += 48 * S
        y = para(d, (M, y), f'“{q}”', F(INTER_M, 50), W - 2 * M, WHITE, 1.22) + 26 * S
        d.line([(M, y), (M + 64 * S, y)], fill=WHITE, width=2 * S); y += 30 * S
        para(d, (M, y), ans, F(INTER_L, 34), W - 2 * M - 60 * S, (170, 170, 170), 1.38)
        save(img, os.path.join(OUT, 'C2', f'{i + 2:02d}_question_{i + 1:02d}.png'))

    a = photo_bg('mercedes_amg_workshop.jpg', H, focus=(0.42, 0.5), ev=0.55)
    img = canvas(vignette(a * ramp(H, 0.5, 0.25), 0.6)); d = ImageDraw.Draw(img)
    chrome(img, '003', 9, n, 'THE ATELIER')
    y = 300 * S; big = F(DISP, 46)
    for ln in ('WE BUILT THE', 'VOM STANDARD', 'TO ANSWER YES', 'TO ALL SEVEN.'):
        text(d, (W / 2, y), ln, big, WHITE, 0.06, anchor='c'); y += big.size * 1.32
    y += 30 * S
    text(d, (W / 2, y), 'Test us.', F(INTER_L, 36), (220, 220, 220), 0, anchor='c')
    end_block(img, 900 * S)
    save(img, os.path.join(OUT, 'C2', '09_end.png'))


def contact(folder, name):
    fs = sorted(f for f in os.listdir(os.path.join(OUT, folder)) if f.endswith('.png'))
    tw_, th = 360, 450; cols = 5 if len(fs) > 8 else 4; rows = (len(fs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw_ + (cols + 1) * 12, rows * th + (rows + 1) * 12), (40, 40, 40))
    for i, f in enumerate(fs):
        im = Image.open(os.path.join(OUT, folder, f)).resize((tw_, th), Image.LANCZOS)
        sheet.paste(im, (12 + (i % cols) * (tw_ + 12), 12 + (i // cols) * (th + 12)))
    sheet.save(os.path.join(OUT, name), quality=90)


if __name__ == '__main__':
    import sys
    which = sys.argv[1:] or ['c1', 'c2']
    if 'c1' in which: c1(); contact('C1', 'contact_C1.jpg')
    if 'c2' in which: c2(); contact('C2', 'contact_C2.jpg')
