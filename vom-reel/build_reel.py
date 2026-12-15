"""VOM MOTORSPORT · Exhibit 006 · THE VOM STANDARD — 9:16 Instagram Reel.

Calendar slot R3 (Sun 13 Dec 2026, 11:00 AM IST). Built only from VOM's own website photos.
Usage: python build_reel.py            -> out/VOM_The_Standard_Reel.mp4 (+ cover)
       python build_reel.py --preview  -> contact sheet of key frames only
"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, 'photos', f + '.jpg')
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 40.0
NF = int(DUR * FPS)
DISP = os.path.join(HERE, 'fonts', 'Michroma-Regular.ttf')
INTER = '/usr/share/fonts/opentype/inter/Inter-Light.otf'
INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Light.ttf'
if not os.path.exists(MONO): MONO = INTER_M
INK = np.array([5, 5, 5], np.float32)          # brand --stage #050505

# ------------------------------------------------------------------ shot list
# (start, end, photo, mode, focal_x, focal_y, move, sweep)
# mode: 'full' = full-bleed 9:16 crop; 'band' = full-width landscape plate on black (low-res sources)
# move: push | pull | left | right | up | still
S = [
    # HOOK — "What happens after you hand us the keys."
    (0.0, 1.0, 'audi_grille_studio', 'band', .5, .5, 'push', False),
    (1.0, 1.5, 'bmw_front_workshop', 'full', .40, .5, 'push', False),
    (1.5, 2.0, 'ferrari_engine', 'full', .5, .5, 'pull', False),
    (2.0, 2.5, 'mercedes_amg_workshop', 'full', .5, .55, 'push', False),
    (2.5, 4.0, 'workshop_service_bays', 'full', .5, .5, 'push', True),
    # TITLE
    (4.0, 6.0, 'atelier_service_reception', 'band', .5, .5, 'right', True),
    # 01 CONSULTATION
    (6.0, 8.0, 'swapnil_ranpise_portrait', 'full', .52, .45, 'push', False),
    (8.0, 10.0, 'atelier_bmw_workshop', 'full', .62, .5, 'left', False),
    # 02 ASSESSMENT
    (10.0, 12.0, 'texa_diagnostic_scanner', 'band', .5, .5, 'push', False),
    (12.0, 14.0, 'service_warning_gauge', 'full', .45, .5, 'push', False),
    # 03 DISCLOSURE
    (14.0, 16.0, 'brake_pad_sensor_check', 'full', .42, .5, 'push', False),
    (16.0, 18.0, 'brake_wear_warning', 'full', .5, .5, 'pull', False),
    # 04 APPROVAL
    (18.0, 20.0, 'bugatti_steering_wheel', 'full', .52, .5, 'push', False),
    (20.0, 22.0, 'mercedes_luxury_interior', 'full', .55, .5, 'right', False),
    # 05 THE WORK — faster cutting, one shot per beat pair
    (22.0, 23.0, 'brake_caliper_service', 'full', .50, .5, 'push', False),
    (23.0, 24.0, 'valvetronic_engine', 'full', .50, .5, 'pull', False),
    (24.0, 25.0, 'mercedes_engine_service', 'full', .50, .5, 'push', False),
    (25.0, 26.0, 'bodywork_restoration', 'full', .45, .5, 'left', False),
    # 06 VERIFICATION
    (26.0, 28.0, 'vom_workshop_porsche', 'full', .50, .55, 'push', True),
    (28.0, 30.0, 'chassis_alignment_jig', 'full', .55, .5, 'up', False),
    # 07 HANDOVER
    (30.0, 32.0, 'porsche_paint_polishing', 'full', .76, .5, 'push', True),
    (32.0, 34.0, 'porsche_service_workshop', 'full', .45, .55, 'pull', False),
    # TAGLINE
    (34.0, 36.0, 'aston_martin_factory', 'full', .42, .55, 'push', True),
]
STATIONS = [   # word-for-word from vomotorsport.com/standard
    ('01', 'CONSULTATION', 'We listen first: how the car feels,\nwhat has changed, how you drive it.'),
    ('02', 'ASSESSMENT', 'A complete manufacturer-level diagnostic\nand physical inspection.'),
    ('03', 'DISCLOSURE', 'Findings shared with photographs and data,\nincluding what the car does not need.'),
    ('04', 'APPROVAL', 'No work begins until you confirm it.'),
    ('05', 'THE WORK', 'One technician, the factory procedure,\ngenuine parts, the correct tools.'),
    ('06', 'VERIFICATION', 'Road-tested, re-scanned and judged\nagainst how the car should feel.'),
    ('07', 'HANDOVER', 'Cleaned, documented and returned in\npristine condition, with our guarantee\non parts and workmanship.'),
]
ST0 = 6.0; STL = 4.0
END_CARD = 36.0
HARD_CUTS = {4.0, 6.0, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0, 34.0, 36.0}   # flash + impact
# every other cut gets a whip


def ease_out(x, p=3): x = np.clip(x, 0, 1); return 1 - (1 - x) ** p
def ease_io(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ grade
def grade(path):
    """Monochrome grade: charcoal blacks, controlled highlights, matched exposure across all photos."""
    im = cv2.imread(path, cv2.IMREAD_COLOR).astype(np.float32) / 255.0
    y = im @ np.array([0.114, 0.587, 0.299], np.float32)          # BGR luma
    lo, hi = np.percentile(y, 0.6), np.percentile(y, 99.6)
    y = np.clip((y - lo) / max(hi - lo, 1e-3), 0, 1)
    m = float(np.median(y)); target = 0.36                       # exposure match
    g = np.clip(np.log(target) / np.log(max(min(m, .95), .05)), 0.7, 1.45)
    y = y ** (0.5 * g + 0.5)
    y = y + 0.10 * np.sin(2 * np.pi * (y - 0.5)) * 0.35 * (1 - y) * y * 4 / 4   # gentle S
    y = 0.035 + 0.925 * (1 - (1 - y) ** 1.0) ** 1.0                  # charcoal floor, highlight roll-off
    hl = np.clip((y - 0.85) / 0.15, 0, 1); y = y - hl * hl * 0.03
    # slightly cool shadows / neutral highlights (barely perceptible, keeps metal "steel")
    out = np.stack([y + 0.010 * (1 - y), y + 0.003 * (1 - y), y], -1)
    return np.clip(out, 0, 1).astype(np.float32)


CACHE = {}
def src(name):
    if name not in CACHE: CACHE[name] = grade(P(name))
    return CACHE[name]


def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
    return (1 - 0.32 * np.clip(d - 0.35, 0, 1) ** 1.5)[..., None].astype(np.float32)
VIG = vignette()
# bottom gradient for text legibility (station text sits between y 1120-1560)
_gy = np.linspace(0, 1, H, dtype=np.float32)
GRAD_B = (1 - 0.84 * ease_io((_gy - 0.38) / 0.30))[:, None, None]
GRAD_T = (1 - 0.35 * ease_io((0.16 - _gy) / 0.16))[:, None, None]


def place(shot, t):
    t0, t1, name, mode, fx, fy, move, sweep = shot
    img = src(name); ih, iw = img.shape[:2]
    k = (t - t0) / (t1 - t0)
    # speed-ramp feel: quick settle in the first 18% then slow drift
    r = 0.62 * ease_out(k / 0.18) * (k < 0.18) + (k >= 0.18) * (0.62 + 0.38 * (k - 0.18) / 0.82)
    if mode == 'band':
        base = W / iw
        z = {'push': 1.0 + 0.10 * r, 'pull': 1.10 - 0.10 * r}.get(move, 1.06)
        s = base * z
        dx = {'right': -40 + 80 * r, 'left': 40 - 80 * r}.get(move, 0)
        cx, cy = iw * fx, ih * fy
        M = np.float32([[s, 0, W / 2 - cx * s + dx], [0, s, H / 2 - cy * s - 180]])
        frame = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple((INK / 255).tolist()))
        return frame
    base = max(W / iw, H / ih)
    z = {'push': 1.04 + 0.10 * r, 'pull': 1.16 - 0.10 * r}.get(move, 1.08)
    s = base * z
    vw, vh = W / s, H / s                                     # visible source window
    cx = np.clip(iw * fx, vw / 2, iw - vw / 2); cy = np.clip(ih * fy, vh / 2, ih - vh / 2)
    span_x = max(0, min(cx - vw / 2, iw - vw / 2 - cx)); span_y = max(0, min(cy - vh / 2, ih - vh / 2 - cy))
    if move == 'left': cx += span_x * (0.6 - 1.2 * r)
    if move == 'right': cx -= span_x * (0.6 - 1.2 * r)
    if move == 'up': cy += span_y * (0.6 - 1.2 * r)
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def light_sweep(frame, k):
    """Soft diagonal light passing across the frame (screen blend) — highlights metal."""
    yy, xx = np.ogrid[0:H, 0:W]
    pos = -0.4 + 1.8 * k
    d = (xx / W * 0.8 + yy / H * 0.45) - pos
    band = np.exp(-(d / 0.07) ** 2).astype(np.float32)[..., None] * 0.20
    return 1 - (1 - frame) * (1 - band)


# ------------------------------------------------------------------ typography
def font(p, s): return ImageFont.truetype(p, s)
def tracked(text, f, tr):
    """RGBA text with letter-spacing (tr in px)."""
    ws = [f.getlength(c) for c in text]
    w = int(sum(ws) + tr * (len(text) - 1)) + 8
    asc, desc = f.getmetrics(); h = asc + desc + 8
    im = Image.new('L', (max(w, 1), h)); d = ImageDraw.Draw(im); x = 4
    for c, cw in zip(text, ws):
        d.text((x, 4), c, font=f, fill=255); x += cw + tr
    return np.asarray(im, np.float32) / 255.0


def lines(text, f, tr, lead):
    parts = [tracked(s, f, tr) for s in text.split('\n')]
    w = max(p.shape[1] for p in parts); h = sum(p.shape[0] for p in parts) + lead * (len(parts) - 1)
    out = np.zeros((h, w), np.float32); y = 0
    for p in parts:
        x = (w - p.shape[1]) // 2; out[y:y + p.shape[0], x:x + p.shape[1]] = p; y += p.shape[0] + lead
    return out


def blit(frame, a, x, y, alpha, color=(1, 1, 1), center=True):
    if alpha <= 0: return
    h, w = a.shape
    if center: x = int(x - w / 2)
    x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    m = a[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * alpha
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - m) + np.array(color, np.float32) * m


def reveal(frame, a, x, y, t, tin, tout=None, rise=34, color=(1, 1, 1)):
    """Slide-up + mask wipe reveal, quick fade out."""
    if t < tin: return
    k = ease_out((t - tin) / 0.38)
    al = k if tout is None else k * np.clip((tout - t) / 0.14, 0, 1)
    if al <= 0: return
    h, w = a.shape
    cut = int(w * min(1, (t - tin) / 0.30 + 0.05))
    b = a.copy(); b[:, cut:] *= 0
    blit(frame, b, x, y + rise * (1 - k), al, color)


F_HOOK = font(DISP, 45); F_TITLE = font(DISP, 74); F_NUM = font(DISP, 150); F_ST = font(DISP, 58)
F_BODY = font(INTER, 37); F_LBL = font(MONO, 26); F_TAG = font(DISP, 56); F_SUB = font(INTER, 36)
T_HOOK1 = tracked('WHAT HAPPENS AFTER', F_HOOK, 6)
T_HOOK2 = tracked('YOU HAND US THE KEYS.', F_HOOK, 6)
T_TITLE1 = tracked('THE VOM', F_TITLE, 14); T_TITLE2 = tracked('STANDARD', F_TITLE, 14)
T_TITLE3 = tracked('SEVEN STEPS. NO SHORTCUTS.', F_LBL, 9)
T_EXH = tracked('EXHIBIT 006', F_LBL, 9)
T_LBL = tracked('THE VOM STANDARD', F_LBL, 9)
ST_IMG = [(tracked(n, F_NUM, 10), tracked(s, F_ST, 9), lines(b, F_BODY, 1, 14)) for n, s, b in STATIONS]
T_TAG1 = tracked('ENGINEERED', F_TAG, 12); T_TAG2 = tracked('TO PERFECTION.', F_TAG, 12)

MARK = np.asarray(Image.open(os.path.join(HERE, 'mark-white.png')).convert('LA'), np.float32)[..., 1] / 255.0
def scaled(a, w):
    h = int(a.shape[0] * w / a.shape[1]); return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
MARK_S = scaled(MARK, 250)
E_VOM = tracked('VOM', font(DISP, 92), 52)
E_FULL = tracked('VELOCITY OPTIMIZED MOTORSPORT', font(MONO, 25), 8)
E_LINE1 = tracked('YOUR CAR WAS NOT BUILT TO A PRICE.', font(INTER_M, 31), 3)
E_LINE2 = tracked('WE DO NOT MAINTAIN IT TO ONE.', font(INTER, 31), 3)
E_CTA = tracked('DM  “KEYS”  TO BEGIN', font(DISP, 40), 8)
E_URL = tracked('VOMOTORSPORT.COM', font(MONO, 27), 10)
E_EX = tracked('EXACTLY AS ENGINEERED.  ·  EXHIBIT 006', font(MONO, 22), 8)


def progress(frame, idx, k):
    """Seven precision ticks — fills as the steps advance."""
    y = 1060; w = 92; gap = 18; x0 = W / 2 - (7 * w + 6 * gap) / 2
    for i in range(7):
        x = int(x0 + i * (w + gap))
        frame[y:y + 4, x:x + w] = frame[y:y + 4, x:x + w] * 0.55 + 0.45 * 0.35
        if i < idx or (i == idx):
            fill = w if i < idx else int(w * ease_out(k / 0.5))
            frame[y:y + 4, x:x + fill] = 1.0


def arc(frame, cx, cy, r, k, thick=5):
    """Tachometer arc (225° sweep) drawn around the mark on the end card, 7 graduations."""
    if k <= 0: return
    img = np.zeros((H, W), np.uint8)
    a0 = 135; sweep = 270 * ease_out(k, 4)
    cv2.ellipse(img, (cx, cy), (r, r), 0, a0, a0 + sweep, 255, thick, cv2.LINE_AA)
    for i in range(8):
        ang = a0 + 270 * i / 7
        if ang > a0 + sweep + 0.1: break
        th = np.deg2rad(ang)
        p1 = (int(cx + (r - 22) * np.cos(th)), int(cy + (r - 22) * np.sin(th)))
        p2 = (int(cx + (r - 6) * np.cos(th)), int(cy + (r - 6) * np.sin(th)))
        cv2.line(img, p1, p2, 255, 3, cv2.LINE_AA)
    m = img.astype(np.float32)[..., None] / 255 * 0.85
    frame[:] = frame * (1 - m) + m


# ------------------------------------------------------------------ frame renderer
def shot_at(t):
    for i, s in enumerate(S):
        if s[0] <= t < s[1]: return i, s
    return None, None


def motion_blur(frame, amount):
    k = int(amount)
    if k < 3: return frame
    ker = np.zeros((1, k), np.float32); ker[0, :] = 1 / k
    return cv2.filter2D(frame, -1, ker)


def render(fi):
    t = fi / FPS
    if t >= END_CARD:
        return end_card(t)
    i, s = shot_at(t)
    fr = place(s, t)
    # whip transitions on soft cuts: blur + offset around the cut
    WH = 0.1
    for c in [x[0] for x in S[1:]] :
        if c in HARD_CUTS: continue
        d = t - c
        if -WH <= d < WH:
            amt = (1 - abs(d) / WH) * 90
            sh = int(np.sign(d if d != 0 else 1) * -1 * (1 - abs(d) / WH) * 70)
            fr = np.roll(motion_blur(fr, amt), sh, axis=1)
    if s[7]:
        fr = light_sweep(fr, (t - s[0]) / (s[1] - s[0]))
    fr = fr * VIG
    # ---- overlays
    if t < 4.0:
        fr = fr * GRAD_B
        reveal(fr, T_HOOK1, W / 2, 1180, t, 0.12, 3.86)
        reveal(fr, T_HOOK2, W / 2, 1262, t, 0.45, 3.86)
    elif t < 6.0:
        fr = fr * GRAD_B
        reveal(fr, T_EXH, W / 2, 1110, t, 4.05, 5.88, rise=18, color=(.66, .66, .66))
        reveal(fr, T_TITLE1, W / 2, 1170, t, 4.12, 5.88)
        reveal(fr, T_TITLE2, W / 2, 1270, t, 4.25, 5.88)
        reveal(fr, T_TITLE3, W / 2, 1400, t, 4.55, 5.88, rise=18, color=(.75, .75, .75))
    elif t < 34.0:
        fr = fr * GRAD_B * GRAD_T
        idx = int((t - ST0) // STL); ts = ST0 + idx * STL; te = ts + STL
        num, ttl, body = ST_IMG[idx]
        blit(fr, T_LBL, W / 2, 220, 0.75 * ease_out((t - 6.0) / 0.4), (.8, .8, .8))
        progress(fr, idx, t - ts)
        reveal(fr, num, W / 2, 1088, t, ts + 0.04, te - 0.04)
        reveal(fr, ttl, W / 2, 1268, t, ts + 0.14, te - 0.04)
        reveal(fr, body, W / 2, 1366, t, ts + 0.34, te - 0.04, rise=20, color=(.86, .86, .86))
    else:
        fr = fr * GRAD_B
        reveal(fr, T_TAG1, W / 2, 1210, t, 34.08, 35.92)
        reveal(fr, T_TAG2, W / 2, 1300, t, 34.22, 35.92)
    # impact flash on hard cuts
    for c in HARD_CUTS:
        d = t - c
        if 0 <= d < 0.1:
            fr = fr + (1 - fr) * (0.55 * (1 - d / 0.1))
    return np.clip(fr, 0, 1)


def end_card(t):
    fr = np.ones((H, W, 3), np.float32) * (INK / 255)
    k = t - END_CARD
    cx, cy = W // 2, 640
    arc(fr, cx, cy, 225, k / 1.1)
    a = ease_out((k - 0.15) / 0.5)
    blit(fr, MARK_S, cx, cy - MARK_S.shape[0] / 2, a)                 # steady logo: no scaling
    reveal(fr, E_VOM, W / 2, 935, t, END_CARD + 0.45, rise=14)
    reveal(fr, E_FULL, W / 2, 1060, t, END_CARD + 0.65, rise=10, color=(.66, .66, .66))
    reveal(fr, E_LINE1, W / 2, 1180, t, END_CARD + 0.95, rise=10)
    reveal(fr, E_LINE2, W / 2, 1230, t, END_CARD + 1.10, rise=10, color=(.75, .75, .75))
    rl = ease_out((k - 1.3) / 0.5)
    if rl > 0:
        w = int(120 * rl); fr[1320:1322, W // 2 - w:W // 2 + w] = 0.5
    reveal(fr, E_CTA, W / 2, 1370, t, END_CARD + 1.45, rise=12)
    reveal(fr, E_URL, W / 2, 1450, t, END_CARD + 1.65, rise=8, color=(.8, .8, .8))
    reveal(fr, E_EX, W / 2, 1530, t, END_CARD + 1.85, rise=8, color=(.54, .54, .54))
    if k < 0.1: fr = fr + (1 - fr) * 0.5 * (1 - k / 0.1)
    fo = np.clip((DUR - t) / 0.35, 0, 1)                               # last 0.35 s to black
    return np.clip(fr * fo, 0, 1)


def to8(fr): return (np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    if '--preview' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1:]] or [0.6, 3.5, 5.2, 7, 11, 15.5, 19, 22.6, 27, 31, 35, 39]
        thumbs = [cv2.resize(to8(render(int(t * FPS))), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        rows = [np.hstack(thumbs[i:i + 6] + [np.zeros_like(thumbs[0])] * (6 - len(thumbs[i:i + 6]))) for i in range(0, len(thumbs), 6)]
        cv2.imwrite(os.path.join(OUT, 'preview.jpg'), np.vstack(rows))
        print('preview written'); sys.exit()
    score = os.path.join(OUT, 'score.wav')
    if not os.path.exists(score):
        subprocess.check_call([sys.executable, os.path.join(HERE, 'score.py'), str(DUR), score])
    final = os.path.join(OUT, 'VOM_The_Standard_Reel.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', score,
                          '-af', 'loudnorm=I=-14:TP=-1.0:LRA=9',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '11', '-profile:v', 'high', '-level', '4.2',
                          '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-maxrate', '20M', '-bufsize', '40M', '-g', '60',
                          '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final], stdin=subprocess.PIPE)
    for fi in range(NF):
        fr = render(fi)
        # BGR order for ffmpeg; images were loaded BGR so channel 0 is blue
        p.stdin.write(to8(fr).tobytes())
        if fi == int(35.2 * FPS):
            cv2.imwrite(os.path.join(OUT, '_tag.jpg'), to8(fr))
        if fi % 150 == 0: print('frame', fi, '/', NF, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', final)
