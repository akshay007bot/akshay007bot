"""VOM carousel · SIGNALS · "Your car speaks before it fails." (8 slides, 4:5)

Real VOM photography only. Technical-dossier layout: one signal per slide, three rows
(You notice / It means / At VOM), and the website's tachometer ring as the running motif.
Usage: /opt/creator/venv/bin/python signals.py   -> out/SIGNALS/*.png + out/contact_SIGNALS.jpg
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from slides import (S, W, H, M, WHITE, GREY, F, DISP, INTER_L, INTER_R, INTER_M, MONO,
                    text, wrap, para, lockup, photo_bg, canvas, ramp, vignette, save, OUT, contact)

N = 8
EXH = '002'
ALBUM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos', 'album')
A = lambda n: os.path.join(ALBUM, f'{n}.jpg')   # client iCloud album 'VOM Car Pix', by index

SIGNALS = [
    (A('205'), (0.5, 0.5), 'THE SQUEAL.',
     'A high, thin squeal when you brake.',
     'Often the pad’s wear indicator touching the disc.',
     'Pads and discs measured against the manufacturer’s minimum thickness.'),
    (A('538'), (0.5, 0.5), 'THE LIGHT.',
     'A warning symbol that stays on after start-up.',
     'A sensor has reached its limit, or a system has logged a fault.',
     'Fault memory read with manufacturer-level diagnostics.'),
    (A('75'), (0.5, 0.5), 'THE SLOW START.',
     'The engine turns over slower on cold mornings.',
     'The battery is losing capacity.',
     'Battery tested; a new one registered to the car where required.'),
    (A('22'), (0.5, 0.5), 'THE REMINDER.',
     'A service message on the instrument cluster.',
     'The car has calculated its own service due date.',
     'Serviced to the manufacturer’s schedule, then reset correctly.'),
    (A('89'), (0.5, 0.5), 'THE PULL.',
     'The steering drifts, or the wheel sits off-centre.',
     'The alignment has shifted, often after a pothole.',
     'Four-wheel alignment set to factory values.'),
    (A('697'), (0.5, 0.45), 'THE SMELL.',
     'A burning-oil smell after a drive.',
     'Often a small leak reaching hot engine parts.',
     'The leak traced to its source; seals replaced to factory torque.'),
]


def dial(img, cx, cy, R, level, ticks=True, alpha=255, width=2):
    """the website tachometer ring: arc, ticks and a needle at level (0..1)."""
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a0, a1 = 135, 405                                       # 270-degree sweep, gap at the bottom
    d.arc([cx - R, cy - R, cx + R, cy + R], a0, a1, fill=(255, 255, 255, 110), width=width * S)
    d.arc([cx - R, cy - R, cx + R, cy + R], a0, a0 + (a1 - a0) * level, fill=(255, 255, 255, 255), width=width * S)
    if ticks:
        for i in range(31):
            a = math.radians(a0 + (a1 - a0) * i / 30); big = i % 5 == 0
            r1 = R - (14 if big else 7) * S
            d.line([(cx + R * 0.93 * math.cos(a), cy + R * 0.93 * math.sin(a)), (cx + r1 * 0.93 * math.cos(a), cy + r1 * 0.93 * math.sin(a))],
                   fill=(255, 255, 255, 200 if big else 90), width=S)
    a = math.radians(a0 + (a1 - a0) * level)
    d.line([(cx - R * 0.12 * math.cos(a), cy - R * 0.12 * math.sin(a)), (cx + R * 0.8 * math.cos(a), cy + R * 0.8 * math.sin(a))],
           fill=(255, 255, 255, 255), width=width * S)
    d.ellipse([cx - 4 * S, cy - 4 * S, cx + 4 * S, cy + 4 * S], fill=(255, 255, 255, 255))
    if alpha < 255: lay.putalpha(lay.getchannel('A').point(lambda v: v * alpha // 255))
    img.alpha_composite(lay)


def brackets(img, x0, y0, x1, y1, L=34, a=150):
    d = ImageDraw.Draw(img); L *= S; c = (255, 255, 255, a); w = S
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=c, width=w); d.line([(x, y), (x, y + sy * L)], fill=c, width=w)


def chrome(img, idx):
    d = ImageDraw.Draw(img); mono = F(MONO, 17)
    text(d, (M, M + 4 * S), f'VOM · EXHIBIT {EXH} · SIGNALS', mono, WHITE, 0.2)
    lockup(img, W - M, M - 4 * S, 34 * S, anchor='r')
    fy = H - M - 10 * S
    d.line([(M, fy - 22 * S), (W - M, fy - 22 * S)], fill=(255, 255, 255, 70), width=S)
    text(d, (M, fy), 'PUNE · EST. 2006', mono, GREY, 0.2)
    text(d, (W - M, fy), f'{idx:02d} / {N:02d}', mono, GREY, 0.2, anchor='r')


def cover():
    a = np.zeros((H, W)); ph_h = 760 * S
    p = photo_bg(A('59'), ph_h, focus=(0.5, 0.5), ev=0.85)
    p *= ramp(ph_h, 0.0, 1.0) ** 1.2
    p[-260 * S:] *= ramp(260 * S, 1.0, 0.18)
    a[H - ph_h:] = p
    img = canvas(vignette(a, 0.4)); d = ImageDraw.Draw(img)
    chrome(img, 1)
    dial(img, W - M - 78 * S, 236 * S, 78 * S, 0.0, alpha=230)
    y = 210 * S
    text(d, (M, y), 'SIX SIGNALS', F(MONO, 18), GREY, 0.2); y += 54 * S
    big = F(DISP, 60)
    for ln in ('YOUR CAR', 'SPEAKS BEFORE', 'IT FAILS.'):
        text(d, (M - 4 * S, y), ln, big, WHITE, 0.06); y += big.size * 1.24
    y += 34 * S
    para(d, (M, y), 'Six signals a German car gives before a small job becomes a large one.', F(INTER_L, 32), 700 * S, (215, 215, 215), 1.38)
    text(d, (W - M, H - M - 92 * S), 'LISTEN  →', F(MONO, 18), WHITE, 0.2, anchor='r')
    save(img, os.path.join(OUT, 'SIGNALS', '01_cover.png'))


def signal(i, ph, foc, title, notice, means, vom):
    box = 760 * S
    top = photo_bg(ph, box, foc, ev=0.9)
    top[:420 * S] *= ramp(420 * S, 0.0, 1.0) ** 1.5
    top *= ramp(box, 1.0, 0.0) ** 0.55
    a = np.zeros((H, W)); a[:box] = top
    img = canvas(a); d = ImageDraw.Draw(img)
    chrome(img, i + 2)
    brackets(img, M, 160 * S, W - M, 600 * S)
    text(d, (M + 18 * S, 600 * S - 34 * S), f'SIGNAL {i + 1:02d} / 06', F(MONO, 16), WHITE, 0.2)
    # title + dial
    y = 690 * S
    text(d, (M - 3 * S, y), title, F(DISP, 58 if len(title) < 13 else 50), WHITE, 0.05)
    dial(img, W - M - 58 * S, y + 30 * S, 58 * S, (i + 1) / 6, ticks=True, width=2)
    # three-row dossier
    y = 836 * S; lab = F(MONO, 15); body = F(INTER_R, 27); bodym = F(INTER_M, 27)
    tx = M + 240 * S; tw_ = W - M - tx
    for k, (label, s, f, col) in enumerate((('YOU NOTICE', notice, body, (205, 205, 205)),
                                            ('IT MEANS', means, body, (205, 205, 205)),
                                            ('AT VOM', vom, bodym, WHITE))):
        d.line([(M, y), (W - M, y)], fill=(255, 255, 255, 60 if k else 140), width=S)
        y += 26 * S
        text(d, (M, y + 7 * S), label, lab, GREY if k < 2 else WHITE, 0.22)
        y = para(d, (tx, y), s, f, tw_, col, 1.4) + 18 * S
    save(img, os.path.join(OUT, 'SIGNALS', f'{i + 2:02d}_signal_{i + 1:02d}.png'))


def end():
    a = photo_bg(A('689'), H, focus=(0.55, 0.5), ev=0.5)
    img = canvas(vignette(a * ramp(H, 0.5, 0.22), 0.6)); d = ImageDraw.Draw(img)
    chrome(img, N)
    dial(img, W / 2, 330 * S, 120 * S, 1.0, alpha=200)
    y = 520 * S; big = F(DISP, 48)
    for ln in ('LISTEN EARLY.', 'IT STAYS A', 'SMALL JOB.'):
        text(d, (W / 2, y), ln, big, WHITE, 0.06, anchor='c'); y += big.size * 1.32
    y += 28 * S
    para(d, (W / 2, y), 'If your car is saying something, let us read it.', F(INTER_L, 32), 860 * S, (220, 220, 220), anchor='c')
    yb = 930 * S
    lockup(img, W / 2, yb, 80 * S, anchor='c')
    yb += 80 * S + 30 * S
    text(d, (W / 2, yb), 'VELOCITY OPTIMIZED MOTORSPORT', F(MONO, 16), (200, 200, 200), 0.3, anchor='c')
    yb += 56 * S; bw, bh = 640 * S, 72 * S
    d.rectangle([W / 2 - bw / 2, yb, W / 2 + bw / 2, yb + bh], outline=(255, 255, 255), width=2 * S)
    f = F(MONO, 18); bb = f.getbbox('R')
    text(d, (W / 2, yb + bh / 2 - (bb[1] + bb[3]) / 2), 'REQUEST A CONSULTATION', f, WHITE, 0.25, anchor='c')
    text(d, (W / 2, yb + bh + 24 * S), 'WHATSAPP · LINK IN BIO', F(MONO, 15), GREY, 0.25, anchor='c')
    save(img, os.path.join(OUT, 'SIGNALS', f'{N:02d}_end.png'))


if __name__ == '__main__':
    cover()
    for i, s in enumerate(SIGNALS): signal(i, *s)
    end()
    contact('SIGNALS', 'contact_SIGNALS.jpg')
