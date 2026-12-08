"""VOM MOTORSPORT · THE VOM STANDARD — v4, trailer cut.

Movie-trailer grammar: engine cold open -> black title cards (flicker-lit Michroma) -> logo reveal on the website's
tachometer ring -> seven-step montage with HUD ring graphics -> silence beat -> 'EXACTLY AS ENGINEERED.' -> exact
website logo lock-up + DM KEYS. Every photo full-bleed; no people. Logo = vomotorsport.com's own vom_logo_white.png.
Run: python vo.py (once) ; python vom_standard_v4.py [--preview t ...]
"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image
sys.argv_saved = sys.argv; sys.argv = [sys.argv[0]]
import vom_standard_v3 as V3                          # depth/atmosphere/bloom/zoom-blur + VO timing data
sys.argv = sys.argv_saved
import build_reel as B
from build_reel import W, H, FPS, ease_out, ease_io, tracked, blit, reveal, font, DISP, INTER, MONO, to8

HERE, OUT, VO, VOL = B.HERE, B.OUT, V3.VO, V3.VOL
DUR = 42.5; NF = int(DUR * FPS)
TITLE, DROP, ME, END = 7.0, 21.5, 33.0, 34.5        # logo reveal, beat drop, music stop, final lock-up

# ------------------------------------------------------------------ edit (all full-bleed, hi-res, no people)
# (start, end, kind, payload...)  kind: shot | card | title | tag | end
def S(t0, t1, p, fx=.5, fy=.5, mv='push', sw=False): return ('shot', t0, t1, (t0, t1, p, 'full', fx, fy, mv, sw))
TL = [
    S(0.0, 0.9, 'workshop_service_bays', mv='push', sw=True),     # engine start, rack focus out of black
    S(0.9, 1.3, 'bmw_front_workshop', .40),
    S(1.3, 1.7, 'ferrari_engine', mv='pull'),
    ('black', 1.7, 2.5, None),
    ('card', 2.5, 4.9, ("YOUR CAR WASN'T", 'BUILT TO A PRICE.')),
    S(4.9, 5.4, 'vom_workshop_porsche', .5, .55, sw=True),
    ('card', 5.4, 7.0, ("WE DON'T", 'MAINTAIN IT TO ONE.')),
    ('title', 7.0, 9.5, None),
]
STEPS = [  # start, num, title, vo key, [(photo, dur, fx, fy, move, sweep)]
    (9.5, '01', 'CONSULTATION', 's1', [('atelier_bmw_workshop', 2.0, .62, .5, 'left', True)]),
    (11.5, '02', 'ASSESSMENT', 's2', [('mercedes_engine_service', 3.0, .5, .45, 'push', True)]),
    (14.5, '03', 'DISCLOSURE', 's3', [('brake_pad_sensor_check', 2.0, .42, .5, 'push', False), ('brake_wear_warning', 2.0, .5, .5, 'pull', False)]),
    (18.5, '04', 'APPROVAL', 's4', [('bugatti_steering_wheel', 1.5, .52, .5, 'push', True), ('porsche_service_workshop', 1.5, .45, .55, 'push', True)]),
    (21.5, '05', 'THE WORK', 's5', [('brake_caliper_service', .75, .5, .5, 'push', False), ('valvetronic_engine', .75, .5, .5, 'pull', False),
                                     ('detailing_technician', .75, .42, .5, 'push', True), ('atelier_specialist_tools', .75, .5, .5, 'left', False),
                                     ('bodywork_restoration', .75, .45, .5, 'push', False), ('chassis_alignment_jig', .75, .55, .5, 'up', False)]),
    (26.0, '06', 'VERIFICATION', 's6', [('mercedes_luxury_interior', 1.75, .55, .5, 'push', False),
                                         ('vom_workshop_porsche', 1.75, .5, .6, 'pull', True)]),
    (29.5, '07', 'HANDOVER', 's7', [('porsche_paint_polishing', 1.75, .76, .5, 'push', True), ('mercedes_amg_workshop', 1.75, .5, .55, 'push', True)]),
]
for s0, n, title, k, shots in STEPS:
    t = s0
    for p, d, fx, fy, mv, sw in shots:
        if d > 0: TL.append(S(t, t + d, p, fx, fy, mv, sw)); t += d
TL += [('black', ME, ME + 0.35, None), ('tag', ME + 0.35, END, None), ('end', END, DUR, None)]
TL.sort(key=lambda x: x[1])
STEP_T = [s[0] for s in STEPS]
HARD = [2.5, 5.4, TITLE] + STEP_T + [ME + 0.35, END]
SOFT = [x[1] for x in TL if x[0] == 'shot' and x[1] not in HARD and x[1] > 0]
DEPTH = {'workshop_service_bays', 'porsche_service_workshop', 'mercedes_amg_workshop'}
VO_AT = [(2.6, 'hook1'), (5.25, 'hook2'), (TITLE + 0.3, 'title')] + [(s[0] + 0.1, s[3]) for s in STEPS] + [(END + 0.35, 'brand'), (39.3, 'cta')]
for i, (t0, k) in enumerate(VO_AT[:-1]):
    assert t0 + VOL[k]['dur'] <= VO_AT[i + 1][0] + 0.02, (k, t0 + VOL[k]['dur'], VO_AT[i + 1][0])
assert VO_AT[-1][0] + VOL['cta']['dur'] < DUR - 0.8

# ------------------------------------------------------------------ exact website logo lock-up
LOGO = np.asarray(Image.open(os.path.join(HERE, 'assets', 'vom_logo_white.png')).convert('RGBA'), np.float32)[..., 3] / 255.0
def lockup(mark_h, alpha_word=1.0):
    """Mark + 'VOM' exactly as the website header: Michroma, tracking 0.6em, cap height 0.375x mark, gap 0.61x mark."""
    mk = cv2.resize(LOGO, (int(LOGO.shape[1] * mark_h / LOGO.shape[0]), mark_h), interpolation=cv2.INTER_AREA)
    cap = 0.375 * mark_h
    f0 = font(DISP, 100); bb = f0.getbbox('V'); px = int(round(100 * cap / (bb[3] - bb[1])))
    f = font(DISP, px); word = tracked('VOM', f, 0.6 * px)
    wb = np.argwhere(word > 0.5); word = word[wb[:, 0].min():wb[:, 0].max() + 1, :]
    gap = int(0.61 * mark_h); w = mk.shape[1] + gap + word.shape[1]
    out = np.zeros((mark_h, w), np.float32); out[:, :mk.shape[1]] = mk
    y = (mark_h - word.shape[0]) // 2 + 1
    out[y:y + word.shape[0], mk.shape[1] + gap:] = np.maximum(out[y:y + word.shape[0], mk.shape[1] + gap:], word * alpha_word)
    return out, mk
LOCK_BUG, _ = lockup(46)
LOCK_END, MARK_END = lockup(150)
MARK_TITLE = cv2.resize(LOGO, (int(LOGO.shape[1] * 300 / LOGO.shape[0]), 300), interpolation=cv2.INTER_AREA)

# ------------------------------------------------------------------ type
F_CARD = font(DISP, 60); F_MONO = font(MONO, 24); F_MONO_S = font(MONO, 21)
CARDS = {}
for x in TL:
    if x[0] == 'card': CARDS[x[1]] = [tracked(l, F_CARD, 8) for l in x[3]]
T_STD = tracked('THE VOM STANDARD', font(DISP, 50), 10)
T_STD2 = tracked('SEVEN STEPS.  NO SHORTCUTS.', F_MONO, 9)
T_TAG = [tracked('EXACTLY AS', font(DISP, 64), 10), tracked('ENGINEERED.', font(DISP, 64), 10)]
F_NUM = font(DISP, 150); F_ST = font(DISP, 54); F_CAP = font(INTER, 37)
def lines_left(text, f, tr, lead):
    parts = [tracked(x, f, tr) for x in text.split('\n')]
    w = max(p.shape[1] for p in parts); h = sum(p.shape[0] for p in parts) + lead * (len(parts) - 1)
    out = np.zeros((h, w), np.float32); y = 0
    for p in parts: out[y:y + p.shape[0], :p.shape[1]] = p; y += p.shape[0] + lead
    return out
def cap_lines(k):
    c = VOL[k]['text']; w = c.split()
    if len(c) <= 30: return c
    b = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))))
    return ' '.join(w[:b]) + '\n' + ' '.join(w[b:])
STEP_IMG = [(tracked(n, F_NUM, 12), tracked(t, F_ST, 10), lines_left(cap_lines(k), F_CAP, 1, 12), tracked(f'STEP {n} / 07', F_MONO_S, 8))
            for _, n, t, k, _s in STEPS]
CORNER = {'tl': tracked('VOM · EXHIBIT 006', F_MONO_S, 7), 'tr': tracked('PUNE · EST. 2006', F_MONO_S, 7),
          'bl': tracked('THE VOM STANDARD', F_MONO_S, 7), 'br': tracked('MAINTAINING THE GERMAN SERVICE STANDARD.', F_MONO_S, 5)}
E_FULL = tracked('VELOCITY OPTIMIZED MOTORSPORT', font(MONO, 25), 8)
E_PUNE = tracked('PUNE  ·  EST. 2006', font(MONO, 24), 9)
E_CTA = tracked('DM  “KEYS”  TO BEGIN', font(DISP, 42), 8)
E_URL = tracked('VOMOTORSPORT.COM', font(MONO, 26), 10)


# ------------------------------------------------------------------ graphics: the website's tachometer ring
def ring(fr, cx, cy, R, t, draw=1.0, needle=None, alpha=0.55, hi_tick=None):
    """Thin double ring with minor/major ticks and a needle, as in the vomotorsport.com hero. draw = reveal 0..1."""
    if draw <= 0: return
    img = np.zeros((H, W), np.uint8); sw = 360 * ease_out(draw, 3); rot = -90 + t * 4
    cv2.ellipse(img, (int(cx), int(cy)), (int(R), int(R)), rot, 0, sw, 150, 2, cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(cy)), (int(R * .9), int(R * .9)), -rot * .7, 0, sw * .82, 110, 1, cv2.LINE_AA)
    for i in range(120):
        a = i * 3
        if a > sw: break
        th = np.deg2rad(a + rot); major = i % 10 == 0
        r0 = R * (0.93 if major else 0.965)
        col = 255 if (hi_tick is not None and major and i // 10 == hi_tick) else (200 if major else 110)
        cv2.line(img, (int(cx + r0 * np.cos(th)), int(cy + r0 * np.sin(th))), (int(cx + R * np.cos(th)), int(cy + R * np.sin(th))),
                 col, 4 if col == 255 else (2 if major else 1), cv2.LINE_AA)
    if needle is not None and draw > .6:
        th = np.deg2rad(needle)
        cv2.line(img, (int(cx + R * .15 * np.cos(th)), int(cy + R * .15 * np.sin(th))), (int(cx + R * 1.06 * np.cos(th)), int(cy + R * 1.06 * np.sin(th))), 235, 2, cv2.LINE_AA)
    m = img.astype(np.float32)[..., None] / 255 * alpha
    fr[:] = fr * (1 - m) + m


def flicker_reveal(fr, a, x, y, t, tin, tout, color=(1, 1, 1)):
    """Trailer title: text strikes on with a light flicker, slight scale settle, holds, then snaps off."""
    if t < tin or t >= tout: return
    k = t - tin; r = np.random.default_rng(int(t * 1000) + int(y))
    fl = 1.0 if k > 0.28 else (r.uniform(0.15, 1.0) if k > 0.04 else 0.0)
    fl *= np.clip((tout - t) / 0.08, 0, 1)
    sc = 1 + 0.05 * (1 - ease_out(k / 0.6, 3))
    b = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR) if sc > 1.002 else a
    blit(fr, b, x, y - (b.shape[0] - a.shape[0]) / 2, fl, color)


def corners(fr, t, a=0.55):
    blit(fr, CORNER['tl'], 70, 230, a, (.7, .7, .7), center=False)
    blit(fr, CORNER['tr'], W - 70 - CORNER['tr'].shape[1], 230, a, (.7, .7, .7), center=False)
    blit(fr, CORNER['bl'], 70, 1650, a, (.55, .55, .55), center=False)


def letterbox_edges(fr, k=1.0):
    """Hairline frame rules (website language) - a graphic border, not bars."""
    c = 0.5 * k
    fr[270:271, 70:W - 70] = fr[270:271, 70:W - 70] * (1 - c) + c * 0.6
    fr[1630:1631, 70:W - 70] = fr[1630:1631, 70:W - 70] * (1 - c) + c * 0.6


# ------------------------------------------------------------------ frame renderer
def item_at(t):
    for x in TL:
        if x[1] <= t < x[2]: return x
    return TL[-1]


GRAD_B = V3.GRAD_B


def shot_pic(x, t):
    s = x[3]
    fr = V3.place_depth(s, t) if s[2] in DEPTH else B.place(s, t)
    for c in SOFT:
        d = t - c
        if -0.09 <= d < 0.09:
            k = 1 - abs(d) / 0.09
            fr = np.roll(B.motion_blur(fr, k * 120), int((-1 if d >= 0 else 1) * k * 90), axis=1)
    if s[7]: fr = B.light_sweep(fr, (t - s[0]) / (s[1] - s[0]))
    fr = V3.bloom(fr, 0.30, streak=0.35 if s[7] else 0.12)
    if s[0] in HARD or s[0] == 0: fr = V3.rack(fr, t - s[0], sig=14 if s[0] == 0 else 11)
    if s[0] in HARD: fr = V3.zoom_blur(fr, 1 - ease_out((t - s[0]) / 0.22))
    return V3.atmosphere(fr, t, 1.0) * B.VIG


def black(t, haze=0.6):
    fr = np.ones((H, W, 3), np.float32) * (B.INK / 255)
    return V3.atmosphere(fr, t, haze)


def frame(fi):
    t = fi / FPS; x = item_at(t); kind = x[0]
    if kind == 'shot':
        fr = shot_pic(x, t)
        if t < 2.5: fr *= np.clip(t / 0.25, 0, 1)                                     # out of black
        if t >= STEP_T[0]:
            fr = fr * GRAD_B * V3.GRAD_T
            i = max(j for j, s0 in enumerate(STEP_T) if s0 <= t); s0 = STEP_T[i]; s1 = STEP_T[i + 1] if i + 1 < len(STEP_T) else ME
            k = (t - s0) / (s1 - s0)
            ring(fr, W * .78, H * .40, 470, t, draw=(t - s0) / 0.5, needle=-90 + 360 * (i + k) / 7, alpha=.5, hi_tick=i)
            num, ttl, cap, lab = STEP_IMG[i]
            reveal(fr, lab, 70 + lab.shape[1] / 2, 1150, t, s0 + .02, s1 - .05, rise=10, color=(.65, .65, .65))
            reveal(fr, num, 70 + num.shape[1] / 2, 1190, t, s0 + .05, s1 - .05)
            reveal(fr, ttl, 70 + ttl.shape[1] / 2, 1370, t, s0 + .14, s1 - .05)
            reveal(fr, cap, 70 + cap.shape[1] / 2, 1460, t, s0 + .3, s1 - .05, rise=14, color=(.88, .88, .88))
            bar(fr, i, k)
            a = .92 * ease_out((t - STEP_T[0]) / .5)
            blit(fr, LOCK_BUG, W / 2 - LOCK_BUG.shape[1] / 2, 200, a, center=False)
        elif t < 2.5:
            pass
        else:
            ring(fr, W / 2, H * .45, 430, t, draw=.999, alpha=.25)
    elif kind == 'black':
        fr = black(t, 0.5)
    elif kind == 'card':
        fr = black(t, 0.9); l1, l2 = CARDS[x[1]]
        ring(fr, W / 2, H / 2, 520, t, draw=(t - x[1]) / 1.2, alpha=.22)
        flicker_reveal(fr, l1, W / 2, 880, t, x[1] + .05, x[2] - .02, (.72, .72, .72))
        flicker_reveal(fr, l2, W / 2, 975, t, x[1] + .22, x[2] - .02)
        fr = V3.streak_line(fr, 1100, np.clip((t - x[1] - .15) / 1.0, 0, 1), .6)
        corners(fr, t); letterbox_edges(fr)
        fr = V3.bloom(fr, .4, streak=.35)
    elif kind == 'title':
        fr = title(t)
    elif kind == 'tag':
        fr = black(t, 0.7); k = t - x[1]
        ring(fr, W / 2, H / 2, 520, t, draw=k / .9, needle=-90 + 330 * ease_out(k / 1.1), alpha=.3)
        flicker_reveal(fr, T_TAG[0], W / 2, 860, t, x[1] + .05, x[2])
        flicker_reveal(fr, T_TAG[1], W / 2, 960, t, x[1] + .2, x[2])
        corners(fr, t); letterbox_edges(fr)
        fr = V3.bloom(fr, .45, streak=.4)
    else:
        fr = end_card(t)
    fr = flash(fr, t)
    return np.clip(shake(fr, t), 0, 1)


def shake(fr, t):
    for c in (2.5, 5.4, TITLE, DROP, ME + 0.35, END):
        d = t - c
        if 0 <= d < 0.22:
            a = 14 * (1 - d / 0.22); r = np.random.default_rng(int(t * 1000))
            M = np.float32([[1.012, 0, -6 + r.uniform(-a, a)], [0, 1.012, -11 + r.uniform(-a, a)]])
            return cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return fr


def flash(fr, t):
    for c in HARD:
        d = t - c
        if 0 <= d < 0.1: return fr + (1 - fr) * 0.45 * (1 - d / 0.1)
    return fr


def bar(fr, idx, k):
    y = 1110; w = 56; gap = 12; x0 = 70
    for i in range(7):
        x = int(x0 + i * (w + gap))
        fr[y:y + 3, x:x + w] = fr[y:y + 3, x:x + w] * .5 + .5 * .32
        if i <= idx:
            f = w if i < idx else int(w * ease_out(k / .3))
            fr[y:y + 3, x:x + f] = 1.0


def title(t):
    k = t - TITLE
    fr = B.place((TITLE, 9.5, 'workshop_service_bays', 'full', .5, .5, 'push', False), t) * 0.14
    fr = V3.atmosphere(fr.astype(np.float32), t, 1.0) * B.VIG
    ring(fr, W / 2, 760, 330, t, draw=k / .8, needle=-90 + 360 * ease_out(k / 2.2), alpha=.6)
    sc = 1 + 0.12 * (1 - ease_out(k / 0.35, 4))
    m = cv2.resize(MARK_TITLE, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) if sc > 1.001 else MARK_TITLE
    blit(fr, m, W / 2, 760 - m.shape[0] / 2, min(1, k / .06))
    fr = V3.streak_line(fr, 760, np.clip((k - .05) / .9, 0, 1), .9)
    flicker_reveal(fr, T_STD, W / 2, 1180, t, TITLE + .5, 9.48)
    reveal(fr, T_STD2, W / 2, 1275, t, TITLE + .8, 9.45, rise=10, color=(.7, .7, .7))
    corners(fr, t); letterbox_edges(fr)
    return V3.bloom(fr, .45, streak=.5)


def end_card(t):
    k = t - END
    fr = black(t, 0.45)
    ring(fr, W / 2, 700, 340, t, draw=k / 1.0, needle=-90 + 360 * ease_out(k / 1.6), alpha=.5)
    # exact lock-up: mark lands first (VO 'This is V-O-M'), then the word mark
    lw = LOCK_END.shape[1]; x0 = W / 2 - lw / 2; y0 = 700 - LOCK_END.shape[0] / 2
    mk_w = MARK_END.shape[1]
    sc = 1 + 0.10 * (1 - ease_out(k / .35, 4))
    mk = cv2.resize(MARK_END, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) if sc > 1.001 else MARK_END
    blit(fr, mk, x0 + mk_w / 2 - mk.shape[1] / 2, y0 - (mk.shape[0] - MARK_END.shape[0]) / 2, min(1, k / .06), center=False)
    word = LOCK_END[:, mk_w:]
    if k > .55:
        wk = ease_out((k - .55) / .6); ww = word.copy(); ww[:, int(ww.shape[1] * wk):] = 0
        blit(fr, ww, x0 + mk_w, y0, 1.0, center=False)
    fr = V3.streak_line(fr, 700, np.clip(k / 1.1, 0, 1), .8)
    reveal(fr, E_FULL, W / 2, 1110, t, END + 1.3, rise=10, color=(.72, .72, .72))
    reveal(fr, E_PUNE, W / 2, 1165, t, END + 1.7, rise=8, color=(.55, .55, .55))
    rl = ease_out((k - 3.4) / .5)
    if rl > 0: w = int(140 * rl); fr[1245:1247, W // 2 - w:W // 2 + w] = .55
    reveal(fr, E_CTA, W / 2, 1290, t, 39.25, rise=12)
    reveal(fr, E_URL, W / 2, 1375, t, 39.55, rise=8, color=(.65, .65, .65))
    fr = V3.bloom(fr, .38, streak=.25)
    return np.clip(fr * np.clip((DUR - t) / .45, 0, 1), 0, 1)


if __name__ == '__main__':
    if '--preview' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--preview') + 1:]] or [0.5, 3.6, 6.4, 8.6, 10.5, 12.3, 20.0, 23.0, 28.5, 31.5, 34.0, 41.0]
        th = [cv2.resize(to8(frame(int(t * FPS))), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        rows = [np.hstack(th[i:i + 6] + [np.zeros_like(th[0])] * (6 - len(th[i:i + 6]))) for i in range(0, len(th), 6)]
        cv2.imwrite(os.path.join(OUT, 'preview_v4.jpg'), np.vstack(rows)); print('preview'); sys.exit()
    sys.path.insert(0, HERE); import score2
    plan = dict(dur=DUR, title=TITLE, sections=STEP_T, end_card=END, music_end=ME, drop=DROP, cuts=SOFT,
                hits=[2.5, 5.4], heartbeat=(), key_t=99,
                wrench=[21.75, 22.5, 23.25, 24.0, 24.75, 25.5], scan=[26.3, 27.8],
                engine=[(0.0, 'start', .95), (1.0, 'rev', .75), (DROP - .05, 'rev', .45)],
                vo=[(t0, os.path.join(VO, k + '.wav')) for t0, k in VO_AT])
    mixwav = os.path.join(OUT, 'mix_v4.wav'); score2.make(plan, mixwav)
    final = os.path.join(OUT, 'VOM_The_Standard_Reel_v4.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', mixwav, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '11', '-profile:v', 'high', '-level', '4.2', '-tune', 'film',
                          '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '60',
                          '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final], stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(to8(frame(fi)).tobytes())
        if fi % 150 == 0: print('frame', fi, '/', NF, flush=True)
    p.stdin.close(); p.wait()
    cv2.imwrite(os.path.join(OUT, 'VOM_The_Standard_Cover_v4.jpg'), to8(title(9.2)), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print('wrote', final)
