"""VOM MOTORSPORT · THE VOM STANDARD — v3 (cinematic: 2.5D depth parallax, haze + dust, zoom-blur impacts, engine cold-open, re-voiced).

Story: philosophy hook -> brand slam -> the seven steps, told by VO -> "exactly as engineered" -> brand end card + DM KEYS.
Run:  python vo.py            (once: voice-over lines -> out/vo/)
      python vom_standard_v2.py [--preview t1 t2 ...]
"""
import json, os, subprocess, sys
import numpy as np, cv2
import build_reel as B                       # grade, framing, typography helpers, brand assets
from build_reel import W, H, FPS, ease_out, ease_io, tracked, lines, blit, reveal, font, DISP, INTER, INTER_M, MONO, to8

HERE = B.HERE; OUT = B.OUT; VO = os.path.join(OUT, 'vo')
VOL = json.load(open(os.path.join(VO, 'lines.json')))
DUR = 40.5; NF = int(DUR * FPS)
END = 32.5; TITLE = 5.0; DROP = 20.5

# ------------------------------------------------------------------ edit decision list
# (photo, seconds, mode, focal_x, focal_y, move, light_sweep)
HOOK = [('audi_grille_studio', 1.2, 'band', .5, .5, 'push', True),          # engine start
        ('bmw_front_workshop', .4, 'full', .40, .5, 'push', False),          # rev cuts
        ('ferrari_engine', .4, 'full', .5, .5, 'pull', False),
        ('mercedes_amg_workshop', 1.5, 'full', .5, .55, 'push', True),
        ('workshop_service_bays', 1.5, 'full', .5, .5, 'push', True)]
SECS = [
    (7.5, '01', 'CONSULTATION', 's1', [('swapnil_ranpise_portrait', 2.0, 'full', .52, .42, 'push', False)]),
    (9.5, '02', 'ASSESSMENT', 's2', [('texa_diagnostic_scanner', 1.5, 'band', .5, .5, 'push', False),
                                      ('mercedes_engine_service', 2.0, 'full', .5, .45, 'push', True)]),
    (13.0, '03', 'DISCLOSURE', 's3', [('brake_pad_sensor_check', 2.25, 'full', .42, .5, 'push', False),
                                       ('brake_wear_warning', 2.25, 'full', .5, .5, 'pull', False)]),
    (17.5, '04', 'APPROVAL', 's4', [('bugatti_steering_wheel', 1.5, 'full', .52, .5, 'push', True),
                                     ('atelier_bmw_workshop', 1.5, 'full', .62, .5, 'left', True)]),
    (20.5, '05', 'THE WORK', 's5', [('brake_caliper_service', 1.0, 'full', .5, .5, 'push', False),
                                     ('valvetronic_engine', 1.0, 'full', .5, .5, 'pull', False),
                                     ('detailing_technician', 1.0, 'full', .42, .5, 'push', True),
                                     ('atelier_specialist_tools', 1.0, 'full', .5, .5, 'left', False),
                                     ('bodywork_restoration', 1.0, 'full', .45, .5, 'push', False)]),
    (25.5, '06', 'VERIFICATION', 's6', [('mercedes_luxury_interior', 1.75, 'full', .55, .5, 'push', False),
                                         ('chassis_alignment_jig', 1.75, 'full', .55, .5, 'up', False)]),
    (29.0, '07', 'HANDOVER', 's7', [('porsche_service_workshop', 1.25, 'full', .45, .55, 'push', True),
                                     ('porsche_paint_polishing', 1.0, 'full', .76, .5, 'push', True),
                                     ('atelier_service_reception', 1.25, 'band', .5, .5, 'right', True)]),
]
# hero shots that get a real 2.5D depth move (subject cut out with rembg, background moves slower)
DEPTH = {'mercedes_amg_workshop', 'workshop_service_bays', 'porsche_service_workshop', 'swapnil_ranpise_portrait'}
SHOTS = []
t = 0.0
for p, d, *r in HOOK: SHOTS.append((t, t + d, p, *r)); t += d
assert abs(t - TITLE) < 1e-6
for s0, *_x, shots in SECS:
    t = s0
    for p, d, *r in shots: SHOTS.append((t, t + d, p, *r)); t += d
SEC_T = [s[0] for s in SECS]
HARD = [TITLE] + SEC_T + [END]
SOFT = [s[0] for s in SHOTS if s[0] not in HARD and s[0] > 0]
VO_AT = [(0.85, 'hook1'), (3.15, 'hook2'), (TITLE + 0.3, 'title')] + [(s[0] + 0.1, s[3]) for s in SECS] + [(END + 0.4, 'brand'), (37.35, 'cta')]
for t0, k in VO_AT[:-1]:
    nxt = VO_AT[VO_AT.index((t0, k)) + 1][0]
    assert t0 + VOL[k]['dur'] <= nxt + 0.02, (k, t0 + VOL[k]['dur'], nxt)

# ------------------------------------------------------------------ type (brand: Michroma display, Inter body, JetBrains Mono labels; #050505 / white / greys)
F_HOOK = font(DISP, 50)
HOOK_T = [(tracked("YOUR CAR WASN'T", F_HOOK, 6), (.72, .72, .72)), (tracked('BUILT TO A PRICE.', F_HOOK, 6), (1, 1, 1)),
          (tracked("WE DON'T", F_HOOK, 6), (.72, .72, .72)), (tracked('MAINTAIN IT TO ONE.', F_HOOK, 6), (1, 1, 1))]
F_NUM = font(DISP, 132); F_TT = font(DISP, 56); F_CAP = font(INTER, 38); F_L = font(MONO, 24)
def caption(k): return VOL[k]['text'].replace('…', ',').replace(' ,', ',')
SEC_T_IMG = []
for s0, num, title, k, shots in SECS:
    cap = caption(k)
    words = cap.split(); half = len(cap) > 34
    if half:   # split into two balanced lines
        best = min(range(1, len(words)), key=lambda i: abs(len(' '.join(words[:i])) - len(' '.join(words[i:]))))
        cap = ' '.join(words[:best]) + '\n' + ' '.join(words[best:])
    SEC_T_IMG.append((tracked(num, F_NUM, 12), tracked(title, F_TT, 10), lines(cap, F_CAP, 1, 12)))
MARK = B.MARK
MARK_TITLE = B.scaled(MARK, 330); MARK_BUG = B.scaled(MARK, 54); MARK_END = B.scaled(MARK, 250)
T_STD = tracked('THE VOM STANDARD', font(DISP, 50), 10)
T_STD2 = tracked('SEVEN STEPS.  NO SHORTCUTS.', F_L, 9)
T_BUG = tracked('VOM', font(DISP, 30), 16)
T_STEP = [tracked(f'STEP {n} / 07', F_L, 8) for _, n, *_ in SECS]
E_VOM = tracked('VOM', font(DISP, 96), 54)
E_FULL = tracked('VELOCITY OPTIMIZED MOTORSPORT', font(MONO, 26), 8)
E_TAG = tracked('EXACTLY AS ENGINEERED.', font(DISP, 36), 8)
E_CTA = tracked('DM  “KEYS”  TO BEGIN', font(DISP, 42), 8)
E_URL = tracked('VOMOTORSPORT.COM  ·  PUNE', font(MONO, 26), 9)


# ------------------------------------------------------------------ cinematic finishing
def bloom(fr, amt=0.32, streak=0.0):
    sm = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip((sm - 0.68) / 0.32, 0, 1) ** 1.5
    glow = cv2.GaussianBlur(hi, (0, 0), 9)
    if streak > 0:   # anamorphic horizontal flare from hot highlights
        glow = glow + streak * cv2.blur(np.clip((sm - 0.82) / 0.18, 0, 1), (151, 1)) * 2.2
    glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)
    return 1 - (1 - fr) * (1 - np.clip(glow * amt, 0, 1))


def rack(fr, dt, dur=0.32, sig=11):
    if dt >= dur: return fr
    s = sig * (1 - ease_out(dt / dur, 2))
    return cv2.GaussianBlur(fr, (0, 0), s) if s > 0.4 else fr


def shake(fr, t):
    for c in HARD:
        d = t - c
        if 0 <= d < 0.22:
            a = 14 * (1 - d / 0.22); r = np.random.default_rng(int(t * 1000))
            M = np.float32([[1.012, 0, -6 + r.uniform(-a, a)], [0, 1.012, -11 + r.uniform(-a, a)]])
            return cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return fr


_gy = np.linspace(0, 1, H, dtype=np.float32)
GRAD_B = (1 - 0.86 * ease_io((_gy - 0.36) / 0.30))[:, None, None]
GRAD_T = (1 - 0.55 * ease_io((0.17 - _gy) / 0.17))[:, None, None]


# ------------------------------------------------------------------ v3: depth, atmosphere, zoom blur
MASKS = os.path.join(OUT, 'masks'); os.makedirs(MASKS, exist_ok=True)
_LAYERS = {}
def layers(name):
    """(foreground RGBA float, clean background plate) for a graded photo; subject cut out with rembg (cached)."""
    if name in _LAYERS: return _LAYERS[name]
    img = B.src(name); ih, iw = img.shape[:2]
    mp = os.path.join(MASKS, name + '.png')
    if not os.path.exists(mp):
        os.environ.setdefault('SSL_CERT_FILE', '/root/.ccr/ca-bundle.crt')
        from rembg import remove, new_session
        from PIL import Image
        global _RS
        if '_RS' not in globals(): _RS = new_session('isnet-general-use')
        cut = remove(Image.open(B.P(name)).convert('RGB'), session=_RS, only_mask=True)
        cut.save(mp)
    m = cv2.imread(mp, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    m = cv2.resize(m, (iw, ih)); m = cv2.GaussianBlur(m, (0, 0), 1.2)
    hole = (cv2.dilate((m > .25).astype(np.uint8), np.ones((15, 15), np.uint8)) * 255)
    sm = 4; small = cv2.resize((img * 255).astype(np.uint8), (iw // sm, ih // sm))
    bg = cv2.inpaint(small, cv2.resize(hole, (iw // sm, ih // sm)), 9, cv2.INPAINT_TELEA)
    bg = cv2.GaussianBlur(cv2.resize(bg, (iw, ih)).astype(np.float32) / 255, (0, 0), 3)
    bg = img * (1 - hole[..., None] / 255) + bg * (hole[..., None] / 255)
    _LAYERS[name] = (m, bg.astype(np.float32)); return _LAYERS[name]


def place_depth(s, t):
    """Camera dolly through two depth planes: background drifts less, subject pushes more (+ slight lateral parallax)."""
    t0, t1, name, mode, fx, fy, move, sw = s
    m, bg = layers(name); img = B.src(name)
    k = (t - t0) / (t1 - t0); r = 0.62 * ease_out(k / 0.18) * (k < 0.18) + (k >= 0.18) * (0.62 + 0.38 * (k - 0.18) / 0.82)
    def warp(src, z, dx, interp=cv2.INTER_CUBIC):
        ih, iw = src.shape[:2]; base = max(W / iw, H / ih); sc = base * z
        vw, vh = W / sc, H / sc
        cx = np.clip(iw * fx, vw / 2, iw - vw / 2) + dx * iw; cy = np.clip(ih * fy, vh / 2, ih - vh / 2)
        M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
        return cv2.warpAffine(src, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
    lat = {'left': 1, 'right': -1}.get(move, 0.6)
    zb = 1.06 + 0.06 * r; zf = 1.06 + 0.12 * r                       # background vs subject push
    b = warp(bg, zb, lat * 0.012 * (r - .5)); f = warp(img, zf, -lat * 0.010 * (r - .5))
    a = warp(m, zf, -lat * 0.010 * (r - .5), cv2.INTER_LINEAR)[..., None]
    b = cv2.GaussianBlur(b, (0, 0), 1.6)                              # shallow depth of field
    return b * (1 - a) + f * a


_rng = np.random.default_rng(3)
_FOG = [cv2.GaussianBlur(_rng.random((H // 8 + 64, W // 8 + 64)).astype(np.float32), (0, 0), s) for s in (9, 16)]
for i in range(2): _FOG[i] = (_FOG[i] - _FOG[i].min()) / (np.ptp(_FOG[i]) + 1e-6)
_DUST = np.c_[_rng.uniform(0, W, 220), _rng.uniform(0, H, 220), _rng.uniform(.6, 2.2, 220), _rng.uniform(-6, 6, 220), _rng.uniform(-14, -3, 220), _rng.uniform(0, 6.28, 220)]

def atmosphere(fr, t, amt=1.0):
    """Drifting workshop haze (screened, lifts the light areas) + dust motes catching the light."""
    o1 = int(t * 6) % 64; o2 = int(t * 3.5) % 64
    f = 0.6 * _FOG[0][o1 // 2:o1 // 2 + H // 8, o1:o1 + W // 8] + 0.4 * _FOG[1][o2:o2 + H // 8, o2 // 2:o2 // 2 + W // 8]
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    lum = fr.mean(2, keepdims=True)
    haze = (0.05 + 0.10 * lum) * f * amt
    fr = 1 - (1 - fr) * (1 - haze)
    img = np.zeros((H, W), np.float32)
    for x, y, r, vx, vy, ph in _DUST:
        px = (x + vx * t * 10) % W; py = (y + vy * t * 10) % H
        cv2.circle(img, (int(px), int(py)), max(1, int(r)), float(0.5 + 0.5 * np.sin(ph + t * 1.7)), -1, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), 1.1)[..., None] * np.clip((lum - .25) * 2.2, 0, 1) * 0.55 * amt
    return np.clip(fr + img, 0, 1)


def zoom_blur(fr, amount):
    """Radial zoom blur (motorsport punch-in) for the first frames after a hard cut."""
    if amount < 0.02: return fr
    acc = fr.copy(); n = 6
    for i in range(1, n):
        z = 1 + amount * 0.16 * i / n
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        acc += cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n


def shot_frame(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]


def picture(t):
    s = shot_frame(t)
    fr = place_depth(s, t) if s[2] in DEPTH else B.place(s, t)
    for c in SOFT:                                    # whip pans on soft cuts
        d = t - c
        if -0.1 <= d < 0.1:
            k = 1 - abs(d) / 0.1
            fr = np.roll(B.motion_blur(fr, k * 110), int((-1 if d >= 0 else 1) * k * 80), axis=1)
    if s[7]: fr = B.light_sweep(fr, (t - s[0]) / (s[1] - s[0]))
    fr = bloom(fr, 0.30, streak=0.35 if s[7] else 0.12)
    if s[0] in HARD or s[0] == 0: fr = rack(fr, t - s[0])
    if s[0] in HARD: fr = zoom_blur(fr, 1 - ease_out((t - s[0]) / 0.22))
    fr = atmosphere(fr, t, 1.0)
    return fr * B.VIG


def frame(fi):
    t = fi / FPS
    if t >= END: return end_card(t)
    if TITLE <= t < SEC_T[0]: fr = title_card(t)
    else:
        fr = picture(t)
        if t < TITLE:
            fr = fr * GRAD_B
            a = [(0.85, 3.05, 0, 1110), (0.97, 3.05, 1, 1190), (3.15, 4.92, 2, 1110), (3.26, 4.92, 3, 1190)]
            for tin, tout, i, y in a:
                reveal(fr, HOOK_T[i][0], W / 2, y, t, tin, tout, color=HOOK_T[i][1])
        else:
            fr = fr * GRAD_B * GRAD_T
            i = max(j for j, s0 in enumerate(SEC_T) if s0 <= t); s0 = SEC_T[i]
            s1 = SEC_T[i + 1] if i + 1 < len(SEC_T) else END
            num, ttl, cap = SEC_T_IMG[i]
            prog(fr, i, t - s0)
            reveal(fr, T_STEP[i], W / 2, 1000, t, s0 + .02, s1 - .05, rise=12, color=(.6, .6, .6))
            reveal(fr, num, W / 2, 1040, t, s0 + .05, s1 - .05)
            reveal(fr, ttl, W / 2, 1212, t, s0 + .15, s1 - .05)
            reveal(fr, cap, W / 2, 1305, t, s0 + .3, s1 - .05, rise=16, color=(.88, .88, .88))
        bug(fr, t)
    fr = flash(fr, t)
    return np.clip(shake(fr, t), 0, 1)


def prog(fr, idx, k):
    y = 975; w = 64; gap = 14; x0 = W / 2 - (7 * w + 6 * gap) / 2
    for i in range(7):
        x = int(x0 + i * (w + gap))
        fr[y:y + 3, x:x + w] = fr[y:y + 3, x:x + w] * .5 + .5 * .32
        if i <= idx:
            f = w if i < idx else int(w * ease_out(k / .5))
            fr[y:y + 3, x:x + f] = 1.0


def bug(fr, t):
    """Persistent brand bug (mark + VOM) top-centre once the steps begin."""
    if t < SEC_T[0]: return
    a = 0.9 * ease_out((t - SEC_T[0]) / 0.5)
    x = W / 2 - (MARK_BUG.shape[1] + 18 + T_BUG.shape[1]) / 2
    blit(fr, MARK_BUG, x, 196, a, center=False)
    blit(fr, T_BUG, x + MARK_BUG.shape[1] + 18, 196 + (MARK_BUG.shape[0] - T_BUG.shape[0]) / 2 + 2, a, center=False)


def flash(fr, t):
    for c in HARD:
        d = t - c
        if 0 <= d < 0.12: return fr + (1 - fr) * 0.5 * (1 - d / 0.12)
    return fr


def streak_line(fr, y, k, strength=1.0):
    """Horizontal light streak travelling across — the 'precision' light."""
    xs = np.arange(W, dtype=np.float32); cx = -300 + (W + 600) * k
    core = np.exp(-((xs - cx) / 260) ** 2) * strength
    ys = np.arange(H, dtype=np.float32)[:, None]
    band = np.exp(-((ys - y) / 3.0) ** 2) * core[None] + np.exp(-((ys - y) / 40.0) ** 2) * core[None] * 0.18
    return 1 - (1 - fr) * (1 - np.clip(band, 0, 1)[..., None])


def title_card(t):
    k = t - TITLE
    bg = B.place((TITLE, SEC_T[0], 'workshop_service_bays', 'full', .5, .5, 'push', False), t) * 0.16
    fr = bg.astype(np.float32) * B.VIG
    sc = 1 + 0.10 * (1 - ease_out(k / 0.35, 4))                    # slam in, then locked steady
    m = cv2.resize(MARK_TITLE, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) if sc > 1.001 else MARK_TITLE
    blit(fr, m, W / 2, 760 - m.shape[0] / 2, min(1, k / 0.08))
    fr = streak_line(fr, 760, np.clip((k - 0.05) / 0.9, 0, 1), 0.9)
    fr = atmosphere(fr, t, 0.8)
    fr = bloom(fr, 0.45, streak=0.5)
    reveal(fr, T_STD, W / 2, 1060, t, TITLE + 0.45, SEC_T[0] - .05)
    reveal(fr, T_STD2, W / 2, 1160, t, TITLE + 0.7, SEC_T[0] - .05, rise=12, color=(.7, .7, .7))
    return fr


def end_card(t):
    fr = np.ones((H, W, 3), np.float32) * (B.INK / 255)
    k = t - END
    B.arc(fr, W // 2, 640, 228, k / 1.1)
    blit(fr, MARK_END, W / 2, 640 - MARK_END.shape[0] / 2, ease_out((k - .1) / .45))
    if k < 1.3: fr = streak_line(fr, 640, np.clip(k / 1.2, 0, 1), 0.7)
    reveal(fr, E_VOM, W / 2, 935, t, END + .4, rise=14)                 # VO: "V-O-M..."
    reveal(fr, E_FULL, W / 2, 1070, t, END + 1.0, rise=10, color=(.7, .7, .7))
    rl = ease_out((k - 2.2) / .5)
    if rl > 0: w = int(130 * rl); fr[1150:1152, W // 2 - w:W // 2 + w] = .5
    reveal(fr, E_TAG, W / 2, 1185, t, END + 2.4, rise=10)
    reveal(fr, E_CTA, W / 2, 1300, t, 37.3, rise=12)                    # VO: "DM KEYS to begin."
    reveal(fr, E_URL, W / 2, 1385, t, 37.6, rise=8, color=(.62, .62, .62))
    fr = bloom(fr, 0.35, streak=0.2)
    fr = flash(fr, t)
    return np.clip(fr * np.clip((DUR - t) / 0.4, 0, 1), 0, 1)


if __name__ == '__main__':
    if '--preview' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1:]] or [0.7, 2.2, 3.0, 4.4, 6.6, 8.5, 18.8, 21.3, 26.6, 29.8, 35.0, 39.0]
        th = [cv2.resize(to8(frame(int(t * FPS))), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        rows = [np.hstack(th[i:i + 6] + [np.zeros_like(th[0])] * (6 - len(th[i:i + 6]))) for i in range(0, len(th), 6)]
        cv2.imwrite(os.path.join(OUT, 'preview_v3.jpg'), np.vstack(rows)); print('preview'); sys.exit()
    plan = dict(dur=DUR, sections=SEC_T, end_card=END, drop=DROP, cuts=SOFT,
                wrench=[20.75, 21.75, 22.75, 23.75, 24.75], scan=[25.8, 27.3], title=TITLE, heartbeat=(1.6, 2.6, 3.6), key_t=99,
                engine=[(0.0, 'start', .95), (1.25, 'rev', .7), (DROP - 0.05, 'rev', .45)],
                vo=[(t0, os.path.join(VO, k + '.wav')) for t0, k in VO_AT])
    sys.path.insert(0, HERE); import score2
    mixwav = os.path.join(OUT, 'mix_v3.wav'); score2.make(plan, mixwav)
    final = os.path.join(OUT, 'VOM_The_Standard_Reel_v3.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', mixwav, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '11', '-profile:v', 'high', '-level', '4.2', '-tune', 'film',
                          '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '60',
                          '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final], stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(to8(frame(fi)).tobytes())
        if fi % 150 == 0: print('frame', fi, '/', NF, flush=True)
    p.stdin.close(); p.wait()
    cv2.imwrite(os.path.join(OUT, 'VOM_The_Standard_Cover_v3.jpg'), to8(title_card(SEC_T[0] - 0.25)), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print('wrote', final)
