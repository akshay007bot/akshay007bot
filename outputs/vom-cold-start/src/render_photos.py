"""Render the photo scenes of the VOM 'Cold Start' reel (0-25s and 30-34.3s).
Output: raw frames piped to ffmpeg -> photos.mp4 (1080x1920, 30fps, 38.33s; black elsewhere)."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS, DUR = 1080, 1920, 30, 38.3333
R = sys.argv[1]                      # work dir
PH = R + "/ph/"
F_DISP = R + "/fonts/Michroma.ttf"
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"
AMBER = (232, 163, 23)
rng = np.random.default_rng(3)

def grade(img):
    g = ImageOps.grayscale(img)
    a = np.asarray(g).astype(np.float32) / 255
    a = np.clip((a - 0.04) / 0.92, 0, 1)
    a = a ** 1.15                                   # deeper shadows
    a = a * a * (3 - 2 * a) * 0.55 + a * 0.45       # soft S-curve
    return a

def scene(path, mode):
    """Return a float32 HxW (scaled 1.12x for push-in) grayscale plate."""
    im = Image.open(PH + path).convert("RGB")
    im = ImageOps.exif_transpose(im)
    SW, SH = int(W * 1.12), int(H * 1.12)
    if mode.startswith("fill"):
        cx = float(mode.split("@")[1]) if "@" in mode else 0.5
        plate = ImageOps.fit(im, (SW, SH), Image.LANCZOS, centering=(cx, 0.5))
        return grade(plate)
    # framed: blurred dark backdrop + sharp panel
    bg = ImageOps.fit(im, (SW, SH), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40))
    bga = grade(bg) * 0.28
    pw = int(SW * 0.86); ph = int(pw * im.height / im.width)
    ph = min(ph, int(SH * 0.5)); pw = int(ph * im.width / im.height)
    panel = grade(im.resize((pw, ph), Image.LANCZOS))
    x, y = (SW - pw) // 2, int(SH * 0.47) - ph // 2
    bga[y:y + ph, x:x + pw] = panel
    # hairline frame
    bga[y - 2:y, x:x + pw] = bga[y + ph:y + ph + 2, x:x + pw] = 0.55
    bga[y:y + ph, x - 2:x] = bga[y:y + ph, x + pw:x + pw + 2] = 0.55
    return bga

def text_layer(items):
    """items: (text, font, size, y_frac, fill, tracking, kind). Returns RGBA numpy."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for t, fpath, size, yf, fill, track, kind in items:
        if kind == "battery":
            cx, cy = W // 2, int(H * yf); bw, bh = 150, 92
            d.rounded_rectangle([cx - bw//2, cy - bh//2, cx + bw//2, cy + bh//2], 12, outline=AMBER, width=9)
            for tx in (cx - 40, cx + 40):
                d.rectangle([tx - 16, cy - bh//2 - 16, tx + 16, cy - bh//2 - 4], fill=AMBER)
            d.line([cx - 56, cy, cx - 24, cy], fill=AMBER, width=8)
            d.line([cx + 24, cy, cx + 56, cy], fill=AMBER, width=8); d.line([cx + 40, cy - 16, cx + 40, cy + 16], fill=AMBER, width=8)
            continue
        if kind == "pill":
            f = ImageFont.truetype(fpath, size); tw = d.textlength(t, font=f)
            cy = int(H * yf); px, py = 46, 30
            d.rounded_rectangle([W/2 - tw/2 - px, cy - size/2 - py, W/2 + tw/2 + px, cy + size/2 + py], 60, fill=(255, 255, 255, 240))
            d.text((W/2, cy), t, font=f, fill=(0, 0, 0, 255), anchor="mm"); continue
        f = ImageFont.truetype(fpath, size)
        for li, line in enumerate(t.split("\n")):
            y = int(H * yf) + li * int(size * 1.25)
            if track:
                widths = [d.textlength(c, font=f) + track for c in line]; x = W / 2 - (sum(widths) - track) / 2
                for c, w in zip(line, widths):
                    d.text((x, y), c, font=f, fill=fill, anchor="lm"); x += w
            else:
                d.text((W / 2, y), line, font=f, fill=fill, anchor="mm")
    # soft shadow for legibility
    a = np.asarray(L).astype(np.float32) / 255
    sh = np.asarray(L.split()[3].filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
    return a, sh

WHITE = (255, 255, 255, 255); GREY = (200, 200, 200, 255); DIM = (150, 150, 150, 255)
# (start, end, photo, mode)
SCENES = [
    (0.0, 6.75, "n881.img", "fill"),
    (6.6, 12.75, "n122.img", "framed"),
    (12.6, 18.55, "n847.img", "framed"),
    (18.4, 25.0, "n123.img", "fill"),
    (29.2, 34.3, "n1.img", "framed"),
]
# (start, end, items)
TEXTS = [
    (0.25, 2.6, [("EXHIBIT 002  ·  LETTERS FROM YOUR CAR", F_MONO, 22, 0.07, DIM, 3, ""),
                 ("Dear Owner,", F_DISP, 56, 0.27, WHITE, 0, ""),
                 ("Your car has something to tell you.", F_BODY, 38, 0.315, GREY, 0, "")]),
    (3.0, 6.45, [("COLD", F_DISP, 120, 0.15, WHITE, 14, ""), ("START.", F_DISP, 120, 0.15 + 0.085, WHITE, 14, ""),
                 ("PUNE  ·  DECEMBER MORNINGS", F_MONO, 24, 0.30, GREY, 4, "")]),
    (7.0, 12.4, [("BATTERY  ·  SHORT TRIPS", F_MONO, 24, 0.73, DIM, 4, ""),
                 ("Slower in the cold.", F_DISP, 50, 0.765, WHITE, 0, "")]),
    (13.0, 18.2, [("FIRST 60 SECONDS", F_MONO, 24, 0.73, DIM, 4, ""),
                  ("High idle, by design.", F_DISP, 50, 0.765, WHITE, 0, "")]),
    (18.8, 24.6, [("", None, 0, 0.115, None, 0, "battery"),
                  ("SLOW START  ·  START-STOP OFF", F_MONO, 24, 0.175, DIM, 4, ""),
                  ("Asking for a check.", F_DISP, 50, 0.21, WHITE, 0, "")]),
    (29.8, 34.0, [("DM 'COLD'", F_DISP, 44, 0.14, None, 0, "pill"),
                  ("Battery & charging check\nbefore the holidays.", F_BODY, 40, 0.205, WHITE, 0, ""),
                  ("+91 91759 18911  ·  BY APPOINTMENT", F_MONO, 24, 0.74, GREY, 4, "")]),
]

plates = [(s, e, scene(p, m)) for s, e, p, m in SCENES]
texts = [(s, e) + text_layer(it) for s, e, it in TEXTS]
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * (((xx - W/2) / (W * 0.75)) ** 2 + ((yy - H/2) / (H * 0.7)) ** 2)
vig = np.clip(vig, 0.25, 1).astype(np.float32)
TOPGRAD = np.clip(0.38 + 0.62 * (yy / (H * 0.48)), 0, 1).astype(np.float32)
grain = [rng.normal(0, 0.035, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

def ramp(t, s, e, fi=0.45, fo=0.45):
    return float(np.clip(min((t - s) / fi, (e - t) / fo), 0, 1))

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", R + "/photos.mp4"],
                      stdin=subprocess.PIPE)
N = int(round(DUR * FPS))
for n in range(N):
    t = n / FPS
    frame = np.zeros((H, W), np.float32)
    for s, e, pl in plates:
        if not (s <= t <= e): continue
        # fades: hard black only at 25.0 / 30.0 / 34.3 boundaries, otherwise cross-dissolve 0.15s overlap
        a = ramp(t, s, e, 0.15 if s > 0.1 and s not in (29.2,) else 0.6, 0.6 if e in (25.0, 34.3) else 0.15)
        p = (t - s) / (e - s); z = 1.12 - 0.08 * p          # slow push-in
        SH_, SW_ = pl.shape; cw, ch = int(SW_ / z * (W / (W * 1.12)) * 1.12 / 1.12), 0
        cw = int(W * 1.12 / z); ch = int(H * 1.12 / z)
        x0, y0 = (SW_ - cw) // 2, (SH_ - ch) // 2
        crop = Image.fromarray(pl[y0:y0 + ch, x0:x0 + cw]).resize((W, H), Image.BILINEAR)
        frame = frame * (1 - a) + np.asarray(crop) * a if a < 1 else np.asarray(crop).copy()
    frame = frame * vig
    if t < 6.9: frame = frame * TOPGRAD   # darken bright foggy sky behind opening text
    # charcoal grade matched to the original cut: dim highlights, deep smooth shadows, soft halation
    frame = 0.95 * np.clip(frame, 0, 1) ** 1.65
    hi = np.clip(frame - 0.45, 0, 1)
    small = Image.fromarray((hi * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    glow = np.asarray(small.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    frame = np.clip(frame + 0.35 * glow, 0, 0.80)
    g = grain[n % 6]; frame = frame + 0.25 * np.kron(g, np.ones((2, 2), np.float32)) * (frame > 0.002)
    rgb = np.repeat(np.clip(frame, 0, 1)[..., None], 3, axis=2)
    for s, e, a, sh in texts:
        k = ramp(t, s, e, 0.5, 0.4)
        if k <= 0: continue
        rgb = rgb * (1 - 0.55 * k * sh[..., None])
        al = a[..., 3:4] * k
        rgb = rgb * (1 - al) + a[..., :3] * al
    ff.stdin.write((rgb * 255).astype(np.uint8).tobytes())
    if n % 150 == 0: print("frame", n, "/", N, flush=True)
ff.stdin.close(); ff.wait(); print("done")
