"""VOM 'Cold Start' reel, v8: client's three Bugatti photos, full-bleed, no boxes,
tight voiceover timing, self-drawn brand cards. Writes video.mp4 + audio.wav in the work dir."""
import sys, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

V = sys.argv[1]                                   # work dir (holds l0..l5.wav)
PH = sys.argv[2]                                  # photo dir
MARK = sys.argv[3]                                # white VOM mark png
F_DISP = sys.argv[4]                              # Michroma
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
W, H, FPS, SR = 1080, 1920, 30, 48000
AMBER = (232, 163, 23)
rng = np.random.default_rng(5)

# ---------------- timeline (driven by the voiceover) ----------------
VO_AT = [0.40, 7.50, 12.80, 18.80, 26.60, 34.70]
DUR = 37.8
T_COLD = VO_AT[0] + 2.90          # "It's cold this morning"
T_LOGO = 26.45
T_DM = VO_AT[4] + 3.60            # "DM cold"
T_END = 34.60

# scenes: (start, end, kind, arg)   photo arg = (file, cx_start, cx_end, z_start, z_end)
SCENES = [
    (0.0, 7.5, "photo", ("n122.img", 0.56, 1.40, 1.00, 1.04)),   # steering: column + red dials + wheel
    (7.5, 12.8, "photo", ("n122.img", 0.70, 1.65, 1.00, 1.05)),  # closer on the EB badge
    (12.8, 18.8, "photo", ("n847.img", 0.50, 1.32, 1.00, 1.04)), # full rev counter + side dials
    (18.8, T_LOGO, "photo", ("n123.img", 0.50, 1.32, 1.00, 1.05)),  # START
    (T_LOGO, T_DM, "card", "logo"),
    (T_DM, T_END, "card", "dm"),
    (T_END, DUR, "card", "end"),
]
XF = 0.40                          # crossfade length

# ---------------- grading ----------------
def grade_src(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("L")
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip((a - 0.03) / 0.94, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))

SRC = {f: grade_src(PH + "/" + f) for f in {s[3][0] for s in SCENES if s[2] == "photo"}}

PLATES = {}
def plate(arg):
    """Borderless composite: sharp photo (width = sw*W) centred, top/bottom feathered into a dark blurred copy."""
    f, cx, sw_, _, _ = arg
    key = (f, cx, sw_)
    if key in PLATES: return PLATES[key]
    src = SRC[f]; PW, PH_ = int(W * 1.06), int(H * 1.06)
    bg = ImageOps.fit(src, (PW, PH_), Image.BILINEAR, centering=(cx, 0.5)).filter(ImageFilter.GaussianBlur(38))
    bga = np.asarray(bg).astype(np.float32) / 255 * 0.30
    iw = int(PW * sw_); ih = int(iw * src.height / src.width)
    im = src.resize((iw, ih), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.0, percent=60, threshold=2))
    x0 = int(PW / 2 - cx * iw); y0 = int(PH_ * 0.50 - ih / 2)
    x0 = min(max(x0, PW - iw), 0)                     # never expose an edge horizontally
    fg = np.zeros((PH_, PW), np.float32); al = np.zeros((PH_, PW), np.float32)
    arr = np.asarray(im).astype(np.float32) / 255
    fg[y0:y0 + ih, :] = arr[:, -x0:-x0 + PW]
    fe = int(ih * 0.16); ramp = np.ones(ih, np.float32)
    ramp[:fe] = np.linspace(0, 1, fe) ** 1.5; ramp[-fe:] = np.linspace(1, 0, fe) ** 1.5
    al[y0:y0 + ih, :] = ramp[:, None]
    out = bga * (1 - al) + fg * al
    PLATES[key] = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    return PLATES[key]

def photo_frame(arg, p):
    _, _, _, z0, z1 = arg
    pl = plate(arg); PW, PH_ = pl.size
    e = p * p * (3 - 2 * p); z = 1.06 / (z0 + (z1 - z0) * e) if False else (z0 + (z1 - z0) * e)
    cw, ch = PW / z, PH_ / z
    x0, y0 = (PW - cw) / 2, (PH_ - ch) / 2
    im = pl.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return np.asarray(im).astype(np.float32) / 255

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.45 * (((xx - W/2) / (W * 0.8)) ** 2 + ((yy - H/2) / (H * 0.75)) ** 2), 0.3, 1)
SHADE = np.clip(0.42 + 0.58 * (yy / (H * 0.30)), 0, 1) * np.clip(0.30 + 0.70 * ((H - yy) / (H * 0.36)), 0, 1)

def charcoal(f):
    f = f * VIG * SHADE
    f = 0.96 * np.clip(f, 0, 1) ** 1.5
    hi = np.clip(f - 0.5, 0, 1)
    g = Image.fromarray((hi * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5))
    f = f + 0.30 * np.asarray(g.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    return np.clip(f, 0, 0.88)

# ---------------- text / cards ----------------
WHITE = (255, 255, 255, 255); GREY = (205, 205, 205, 255); DIM = (150, 150, 150, 255)
mark = Image.open(MARK).convert("RGBA")

def tracked(d, y, text, font, fill, track):
    widths = [d.textlength(c, font=font) + track for c in text]; x = W / 2 - (sum(widths) - track) / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=font, fill=fill, anchor="lm"); x += w

def layer(items):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for it in items:
        kind = it[0]
        if kind == "text":
            _, t, fp, size, yf, fill, track = it; f = ImageFont.truetype(fp, size)
            for li, line in enumerate(t.split("\n")):
                y = int(H * yf) + li * int(size * 1.3)
                if track: tracked(d, y, line, f, fill, track)
                else: d.text((W / 2, y), line, font=f, fill=fill, anchor="mm")
        elif kind == "battery":
            cy = int(H * it[1]); cx = W // 2; bw, bh = 132, 80
            d.rounded_rectangle([cx - bw//2, cy - bh//2, cx + bw//2, cy + bh//2], 11, outline=AMBER, width=8)
            for tx in (cx - 34, cx + 34): d.rectangle([tx - 14, cy - bh//2 - 14, tx + 14, cy - bh//2 - 3], fill=AMBER)
            d.line([cx - 50, cy, cx - 20, cy], fill=AMBER, width=7); d.line([cx + 20, cy, cx + 50, cy], fill=AMBER, width=7)
            d.line([cx + 35, cy - 15, cx + 35, cy + 15], fill=AMBER, width=7)
        elif kind == "pill":
            _, t, size, yf = it; f = ImageFont.truetype(F_DISP, size); tw = d.textlength(t, font=f); cy = int(H * yf)
            d.rounded_rectangle([W/2 - tw/2 - 46, cy - size/2 - 30, W/2 + tw/2 + 46, cy + size/2 + 30], 60, fill=(255, 255, 255, 245))
            d.text((W / 2, cy), t, font=f, fill=(0, 0, 0, 255), anchor="mm")
        elif kind == "logo":                       # mark + V O M lockup
            _, yf = it; mh = 118; m = mark.resize((int(mark.width * mh / mark.height), mh), Image.LANCZOS)
            f = ImageFont.truetype(F_DISP, 66); word = "V O M"; tw = d.textlength(word, font=f)
            total = m.width + 54 + tw; x = int(W / 2 - total / 2); cy = int(H * yf)
            L.alpha_composite(m, (x, cy - mh // 2)); d.text((x + m.width + 54, cy), word, font=f, fill=WHITE, anchor="lm")
        elif kind == "mark":
            _, yf, mh = it; m = mark.resize((int(mark.width * mh / mark.height), mh), Image.LANCZOS)
            L.alpha_composite(m, (W // 2 - m.width // 2, int(H * yf) - mh // 2))
    a = np.asarray(L).astype(np.float32) / 255
    sh = np.asarray(L.split()[3].filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255
    return a, sh

TEXTS = [
    (0.55, T_COLD - 0.15, [("text", "EXHIBIT 002  ·  LETTERS FROM YOUR CAR", F_MONO, 22, 0.075, DIM, 3),
                           ("text", "Dear Owner,", F_DISP, 58, 0.755, WHITE, 0),
                           ("text", "Your car has something to tell you.", F_BODY, 40, 0.80, GREY, 0)]),
    (T_COLD, 7.35, [("text", "COLD", F_DISP, 124, 0.095, WHITE, 14), ("text", "START.", F_DISP, 124, 0.095 + 0.088, WHITE, 14),
                    ("text", "PUNE  ·  DECEMBER MORNINGS", F_MONO, 24, 0.245, GREY, 4)]),
    (7.75, 12.65, [("text", "BATTERY  ·  SHORT TRIPS", F_MONO, 24, 0.765, DIM, 4),
                   ("text", "Slower in the cold.", F_DISP, 52, 0.80, WHITE, 0)]),
    (13.05, 18.65, [("text", "FIRST 60 SECONDS", F_MONO, 24, 0.765, DIM, 4),
                    ("text", "High idle, by design.", F_DISP, 52, 0.80, WHITE, 0)]),
    (19.05, 26.3, [("battery", 0.715), ("text", "SLOW START  ·  START-STOP OFF", F_MONO, 24, 0.765, DIM, 4),
                   ("text", "Asking for a check.", F_DISP, 52, 0.80, WHITE, 0)]),
    (T_LOGO + 0.15, T_DM - 0.1, [("logo", 0.47),
                   ("text", "VELOCITY OPTIMIZED MOTORSPORT  ·  PUNE", F_MONO, 22, 0.525, GREY, 4),
                   ("text", "INDEPENDENT ATELIER  ·  GERMAN & EUROPEAN CARS", F_MONO, 18, 0.55, DIM, 3)]),
    (T_DM + 0.1, T_END - 0.1, [("pill", "DM 'COLD'", 44, 0.42),
                   ("text", "Battery & charging check\nbefore the holidays.", F_BODY, 40, 0.485, WHITE, 0),
                   ("text", "+91 91759 18911  ·  BY APPOINTMENT", F_MONO, 24, 0.575, GREY, 4)]),
    (T_END + 0.1, DUR + 1, [("mark", 0.44, 96),
                   ("text", "See you at the atelier.", F_DISP, 46, 0.505, WHITE, 0),
                   ("text", "EXACTLY AS ENGINEERED.", F_MONO, 20, 0.545, DIM, 5)]),
]
LAYERS = [(s, e) + layer(it) for s, e, it in TEXTS]

def env(t, s, e, fi, fo):
    return float(np.clip(min((t - s) / fi if fi else 1, (e - t) / fo if fo else 1), 0, 1))

# ---------------- render video ----------------
grain = [rng.normal(0, 0.012, (H // 2, W // 2)).astype(np.float32) for _ in range(4)]
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", V + "/video_raw.mp4"],
                      stdin=subprocess.PIPE)
N = int(round(DUR * FPS))
for n in range(N):
    t = n / FPS
    base = np.zeros((H, W), np.float32); wsum = 0.0
    for i, (s, e, kind, arg) in enumerate(SCENES):
        if not (s - XF / 2 <= t <= e + XF / 2): continue
        fi = XF if i > 0 else 0.5; fo = XF if i < len(SCENES) - 1 else 0.9
        a = env(t, s - (XF / 2 if i > 0 else 0), e + (XF / 2 if i < len(SCENES) - 1 else 0), fi, fo)
        if a <= 0: continue
        if kind == "photo":
            img = charcoal(photo_frame(arg, (t - s) / (e - s)))
        else:
            img = np.zeros((H, W), np.float32)
        base = base * (1 - a) + img * a if wsum else img * a; wsum = 1
    g = grain[n % 4]; base = np.clip(base + np.kron(g, np.ones((2, 2), np.float32)) * (base > 0.01), 0, 1)
    rgb = np.repeat(base[..., None], 3, axis=2)
    for s, e, a, sh in LAYERS:
        k = env(t, s, e, 0.45, 0.35)
        if k <= 0: continue
        rgb = rgb * (1 - 0.5 * k * sh[..., None]); al = a[..., 3:4] * k
        rgb = rgb * (1 - al) + a[..., :3] * al
    ff.stdin.write((np.clip(rgb, 0, 1) * 255).astype(np.uint8).tobytes())
    if n % 300 == 0: print("frame", n, "/", N, flush=True)
ff.stdin.close(); ff.wait()

# ---------------- audio: music bed + sfx + voice ----------------
NA = int(SR * DUR); ta = np.arange(NA) / SR
from scipy.signal import lfilter
def lp(x, a): return lfilter([a], [1, a - 1], x)
def fr(n): return 440 * 2 ** ((n - 69) / 12)
def envl(n, att, rel):
    e = np.ones(n); a = int(att * SR); r = int(rel * SR); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r); return e
CH = [(0, 7.5, [38, 50, 57, 62, 65]), (7.5, 12.8, [34, 46, 53, 62, 65]), (12.8, 18.8, [31, 43, 50, 58, 62]),
      (18.8, T_LOGO, [33, 45, 52, 61, 64]), (T_LOGO, DUR, [38, 50, 57, 62, 69])]
pad = np.zeros(NA)
for s, e, notes in CH:
    i0, i1 = int(s * SR), min(NA, int((e + 1.2) * SR)); tt = ta[i0:i1]; seg = np.zeros(i1 - i0)
    for nn in notes:
        for dt in (-0.07, 0.0, 0.06):
            ph = rng.uniform(0, 6.28); f0 = fr(nn + dt)
            seg += (0.55 if nn < 45 else 0.25) * (np.sin(2 * np.pi * f0 * tt + ph) + 0.25 * np.sin(4 * np.pi * f0 * tt + ph))
    pad[i0:i1] += seg * envl(i1 - i0, 1.0, 1.2) * (1 + 0.15 * np.sin(2 * np.pi * 0.18 * tt))
pad = lp(pad, 0.08); pad /= np.abs(pad).max()
air = lp(rng.standard_normal(NA), 0.02); air /= np.abs(air).max()
music = (0.8 * pad + 0.12 * air) * np.clip(ta / 1.2, 0, 1) * np.clip((DUR - ta) / 2.0, 0, 1)
sfx = np.zeros(NA)
def add(x, at, g):
    i = int(at * SR); x = x[:NA - i]; sfx[i:i + len(x)] += g * x
def boom(d=3.0):
    tt = np.arange(int(d * SR)) / SR; f = 55 * np.exp(-tt * 1.2) + 28
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6) + 0.3 * lp(rng.standard_normal(len(tt)), 0.05) * np.exp(-tt * 6)
    return x / np.abs(x).max()
def tick():
    tt = np.arange(int(0.04 * SR)) / SR; return (np.sin(2 * np.pi * 3200 * tt) + 0.6 * np.sin(2 * np.pi * 5100 * tt)) * np.exp(-tt * 180)
def riser(d):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n); y = 0; a = np.linspace(0.01, 0.35, n)
    for i in range(n): y += a[i] * (x[i] - y); out[i] = y
    return out / np.abs(out).max() * np.linspace(0, 1, n) ** 2
def shimmer(d=3.0):
    tt = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * fr(nn) * tt) for nn in (86, 93, 98))
    return x / 3 * np.exp(-tt * 1.5) * np.clip(tt / 0.02, 0, 1)
add(boom(), T_COLD, 0.9)
for k in np.arange(7.5, 18.8, 1.0): add(tick(), k, 0.16 if k < 12.8 else 0.11)
add(riser(1.4), T_LOGO - 1.4, 0.35); add(boom(3.5), T_LOGO, 1.0)
add(shimmer(), T_DM, 0.25); add(shimmer(3.2), T_END, 0.3)
vo = np.zeros(NA)
for i, at in enumerate(VO_AT):
    x, _ = sf.read(f"{V}/l{i}.wav"); x = x / np.abs(x).max() * 0.9; j = int(at * SR); x = x[:NA - j]; vo[j:j + len(x)] += x
from scipy.ndimage import uniform_filter1d
duck = 1 - 0.45 * np.clip(uniform_filter1d(np.abs(vo), int(0.3 * SR)) / 0.08, 0, 1)
mix = 0.30 * music * duck + 0.55 * sfx + 0.95 * vo
sf.write(V + "/audio_raw.wav", mix / np.abs(mix).max() * 0.9, SR)
print("done", N, "frames")
