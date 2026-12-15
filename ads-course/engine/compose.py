"""Turn captured UI events + narration into a screen-recording style MP4.

Cursor moves, click ripples, smooth zooms, spotlight highlights, subtitles.
"""
import json
import math
import os
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/truetype/inter/Inter-Medium.ttf"
FONT_B = "/usr/share/fonts/truetype/inter/Inter-Bold.ttf"

DUR = {"move": 0.75, "click": 0.3, "zoom": 0.9, "unzoom": 0.7, "mark": 0.45, "unmark": 0.0}
GAP_BEFORE = {"move", "zoom", "unzoom", "mark", "pause"}


def _find_font(path, fallback_glob):
    if os.path.exists(path):
        return path
    out = subprocess.run(["fc-match", "-f", "%{file}", fallback_glob], capture_output=True, text=True).stdout
    return out


FONT = _find_font(FONT, "Inter:medium")
FONT_B = _find_font(FONT_B, "Inter:bold")


def ease(p):
    p = max(0.0, min(1.0, p))
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def wav_dur(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def fit_cam(box, pad, maxz):
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    cw = max(w + 2 * pad, (h + 2 * pad) * 16 / 9, W / maxz)
    if cw >= W:
        return (0.0, 0.0, float(W), float(H))
    ch = cw * 9 / 16
    x0 = min(max(cx - cw / 2, 0), W - cw)
    y0 = min(max(cy - ch / 2, 0), H - ch)
    return (x0, y0, cw, ch)


FULL = (0.0, 0.0, float(W), float(H))


def lerp_cam(a, b, p):
    return tuple(a[i] + (b[i] - a[i]) * p for i in range(4))


def split_captions(text, maxlen=95):
    import re
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    out = []
    for s in sents:
        while len(s) > maxlen:
            cut = -1
            for sep in [", ", "; ", " - ", " and ", " so ", " "]:
                cut = s.rfind(sep, 30, maxlen)
                if cut > 0:
                    cut += len(sep) if sep in (", ", "; ") else 0
                    break
            if cut <= 0:
                cut = maxlen
            out.append(s[:cut].strip())
            s = s[cut:].strip()
        if s:
            out.append(s)
    return out


def make_cursor(scale=1.5):
    pts = [(0, 0), (0, 22), (5.5, 17), (9.5, 26), (13, 24.5), (9, 16), (16, 16)]
    S = 4
    big = Image.new("RGBA", (int(26 * scale * S), int(32 * scale * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    P = [((x + 2) * scale * S, (y + 2) * scale * S) for x, y in pts]
    shadow = Image.new("RGBA", big.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + 3 * S, y + 4 * S) for x, y in P], fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
    big = Image.alpha_composite(big, shadow)
    d = ImageDraw.Draw(big)
    d.polygon(P, fill=(0, 0, 0, 255))
    inner = [((x + 2) * scale * S, (y + 2) * scale * S) for x, y in
             [(1.6, 3.6), (1.6, 18.4), (5.9, 14.6), (10, 23.6), (11.2, 23.1), (7.2, 14.4), (12.6, 14.4)]]
    d.polygon(inner, fill=(255, 255, 255, 255))
    return big.resize((big.width // S, big.height // S), Image.LANCZOS), (2 * scale, 2 * scale)


class CaptionCache:
    def __init__(self):
        self.font = ImageFont.truetype(FONT, 36)
        self.lfont = ImageFont.truetype(FONT_B, 22)
        self.cache = {}

    def wrap(self, text, maxw):
        words, lines, cur = text.split(), [], ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if self.font.getlength(t) > maxw and cur:
                lines.append(cur)
                cur = w_
            else:
                cur = t
        if cur:
            lines.append(cur)
        return lines

    def get(self, text, label):
        key = (text, label)
        if key in self.cache:
            return self.cache[key]
        lines = self.wrap(text, 1500)
        lh = 48
        tw = max(self.font.getlength(l) for l in lines)
        lw = self.lfont.getlength(label.upper()) if label else 0
        bw = int(max(tw, lw) + 64)
        bh = int(len(lines) * lh + 34 + (34 if label else 0))
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), 18, fill=(14, 18, 28, 215))
        y = 16
        if label:
            d.text((32, y + 2), label.upper(), font=self.lfont, fill=(255, 196, 0, 255))
            y += 34
        for l in lines:
            d.text(((bw - self.font.getlength(l)) / 2, y), l, font=self.font, fill=(255, 255, 255, 255))
            y += lh
        self.cache[key] = im
        return im


def build_timeline(scenes_events, audio_durs, labels):
    """Return list of timed segments and scene start times."""
    segs, scene_starts, t = [], [], 0.0
    for ev, ad, label in zip(scenes_events, audio_durs, labels):
        inherent = []
        for e in ev:
            if e["e"] == "cut":
                inherent.append(e.get("fade", 0))
            elif e["e"] == "frame":
                inherent.append(e["d"])
            elif e["e"] == "pause":
                inherent.append(e["d"])
            else:
                inherent.append(DUR[e["e"]])
        total = sum(inherent)
        L = max(ad + 0.7, total + 0.6)
        extra = L - total
        slots = [i for i, e in enumerate(ev) if e["e"] in GAP_BEFORE]
        nslots = len(slots) + 1  # + end slot
        gap = extra / nslots
        first_gap = min(gap, 0.5) if slots and slots[0] <= 1 else gap
        rest = extra - first_gap if slots else extra
        gap_others = rest / (nslots - 1) if slots else 0
        scene_starts.append((t, ad, label))
        segs.append({"t": t, "d": 0, "e": "scene"})
        st = t
        for i, (e, d) in enumerate(zip(ev, inherent)):
            if i in slots:
                st += first_gap if i == slots[0] else gap_others
            seg = dict(e)
            seg["t"], seg["d"] = st, d
            segs.append(seg)
            st += d
        t += L
    return segs, scene_starts, t


def render(scenes_events, audio_paths, labels, texts, out_mp4, music=None):
    audio_durs = [wav_dur(p) for p in audio_paths]
    segs, scene_starts, T = build_timeline(scenes_events, audio_durs, labels)
    # ---- audio track
    sr = 22050
    with wave.open(audio_paths[0]) as w:
        sr = w.getframerate()
    track = np.zeros(int((T + 1) * sr), dtype=np.float32)
    captions = []
    for (st, ad, label), p, text in zip(scene_starts, audio_paths, texts):
        with wave.open(p) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        s = int((st + 0.2) * sr)
        track[s:s + len(a)] += a
        chunks = split_captions(text)
        tot = sum(len(c) for c in chunks) or 1
        ct = st + 0.2
        for c in chunks:
            d = ad * len(c) / tot
            captions.append((ct, ct + d, c, label))
            ct += d
    pk = np.abs(track).max() or 1
    track = track / pk * 0.89
    narr = out_mp4 + ".narr.wav"
    with wave.open(narr, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((track * 32767).astype(np.int16).tobytes())
    write_srt(captions, out_mp4.rsplit(".", 1)[0] + ".srt")

    # ---- video
    cursor, hot = make_cursor()
    capc = CaptionCache()
    imgcache = {}

    def load(p):
        if p not in imgcache:
            if len(imgcache) > 6:
                imgcache.pop(next(iter(imgcache)))
            imgcache[p] = Image.open(p).convert("RGB")
        return imgcache[p]

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", narr]
    if music:
        cmd += ["-stream_loop", "-1", "-i", music, "-filter_complex",
                "[2:a]volume=0.10[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    base = prev_base = None
    on_slide = False
    fade = (0, 0)  # (start, dur)
    cur = (W * 0.6, H * 0.55)
    cam = FULL
    marks = []  # (box, t_start, color)
    marks_off = None
    ripples = []
    si = 0
    active = None
    a_from = None
    cap_pos_top = False
    last_cap = None
    layer_key = layer_img = None
    nframes = int(T * FPS)
    for fi in range(nframes):
        t = fi / FPS
        # start new segments
        while si < len(segs) and segs[si]["t"] <= t + 1e-6:
            s = segs[si]
            si += 1
            e = s["e"]
            if e == "scene":
                if marks:
                    marks_off = t
            elif e in ("cut", "frame"):
                if base is not None and s["e"] == "cut" and s.get("fade", 0) > 0:
                    prev_base, fade = base, (s["t"], s["fade"])
                else:
                    fade = (0, 0)
                base = s["img"]
                on_slide = s.get("slide", False)
            elif e == "move":
                active, a_from = s, cur
            elif e == "click":
                ripples.append((s["at"], s["t"]))
            elif e == "zoom":
                active, a_from = s, cam
                s["target"] = fit_cam(s["box"], s.get("pad", 60), s.get("max", 2.2))
            elif e == "unzoom":
                active, a_from = s, cam
                s["target"] = FULL
            elif e == "mark":
                if marks_off is not None:
                    marks, marks_off = [], None
                marks.append((s["box"], s["t"], s.get("color", "y")))
            elif e == "unmark":
                marks_off = t
        if marks_off is not None and t - marks_off > 0.3:
            marks, marks_off = [], None
        # progress active tween
        if active is not None:
            p = ease((t - active["t"]) / max(active["d"], 1e-3))
            if active["e"] == "move":
                tx, ty = active["to"]
                # slight arc
                mx = a_from[0] + (tx - a_from[0]) * p
                my = a_from[1] + (ty - a_from[1]) * p - math.sin(p * math.pi) * 30
                cur = (mx, my)
            else:
                cam = lerp_cam(a_from, active["target"], p)
            if p >= 1:
                active = None
        # ---- scene layer (cached)
        fp = 1.0
        if fade[1] > 0:
            fp = min(1.0, (t - fade[0]) / fade[1])
        mstate = tuple((tuple(b), round(min(1, (t - ts) / 0.45), 2)) for b, ts, c in marks)
        moff = round(min(1, (t - marks_off) / 0.3), 2) if marks_off is not None else 0
        key = (base, prev_base if fp < 1 else None, round(fp, 3), tuple(round(v, 1) for v in cam), mstate, moff)
        if key != layer_key:
            src = load(base)
            if fp < 1 and prev_base:
                src = Image.blend(load(prev_base), src, ease(fp))
            if cam != FULL:
                img = src.resize((W, H), Image.BILINEAR, box=(cam[0], cam[1], cam[0] + cam[2], cam[1] + cam[3]))
            else:
                img = src.copy()
            if marks:
                img = draw_marks(img, marks, t, cam, marks_off)
            layer_key, layer_img = key, img
        frame = layer_img.copy()
        z = W / cam[2]
        # ripples
        ripples = [r for r in ripples if t - r[1] < 0.6]
        if ripples:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for (x, y), ts in ripples:
                p = (t - ts) / 0.6
                if p < 0:
                    continue
                ox, oy = (x - cam[0]) * z, (y - cam[1]) * z
                r = 12 + 46 * ease(p)
                a = int(200 * (1 - p))
                d.ellipse((ox - r, oy - r, ox + r, oy + r), outline=(255, 170, 0, a), width=6)
                d.ellipse((ox - 16, oy - 16, ox + 16, oy + 16), fill=(255, 170, 0, int(110 * (1 - p))))
            frame.paste(ov, (0, 0), ov)
        # cursor
        ox, oy = (cur[0] - cam[0]) * z, (cur[1] - cam[1]) * z
        if not on_slide:
            frame.paste(cursor, (int(ox - hot[0]), int(oy - hot[1])), cursor)
        # caption
        cap = next((c for c in captions if c[0] <= t < c[1]), None)
        if cap:
            if cap is not last_cap or on_slide:
                last_cap = cap
                cap_pos_top = False
            mark_low = any(((b[1] + b[3]) - cam[1]) * z > H - 230 for b, _, _ in marks)
            if not on_slide and (oy > H - 260 or mark_low):
                cap_pos_top = True
            ci = capc.get(cap[2], cap[3])
            x = (W - ci.width) // 2
            y = 36 if cap_pos_top else H - ci.height - 40
            frame.paste(ci, (x, y), ci)
        ff.stdin.write(frame.tobytes())
        if fi % 300 == 0:
            print(f"\r  frame {fi}/{nframes} ({fi / FPS:.0f}s)", end="", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(narr)
    print(f"\n  wrote {out_mp4} ({T:.1f}s)")
    return T


def draw_marks(img, marks, t, cam, marks_off):
    z = W / cam[2]
    alpha_off = 1.0
    if marks_off is not None:
        alpha_off = max(0.0, 1 - (t - marks_off) / 0.3)
    p_in = min(1.0, min((t - ts) / 0.45 for _, ts, _ in marks))
    dim = 0.42 * ease(p_in) * alpha_off
    rects = []
    for b, ts, c in marks:
        p = ease((t - ts) / 0.45)
        x, y, w, h = [(b[0] - cam[0]) * z, (b[1] - cam[1]) * z, b[2] * z, b[3] * z]
        g = 10 + 30 * (1 - p)
        rects.append((x - g, y - g, x + w + g, y + h + g, p))
    if dim > 0.01:
        mask = Image.new("L", (W, H), int(255 * dim))
        md = ImageDraw.Draw(mask)
        for x0, y0, x1, y1, p in rects:
            md.rounded_rectangle((x0, y0, x1, y1), 12, fill=0)
        dark = Image.new("RGB", (W, H), (10, 14, 24))
        img = Image.composite(dark, img, mask)
    d = ImageDraw.Draw(img)
    for x0, y0, x1, y1, p in rects:
        if alpha_off < 0.5:
            continue
        d.rounded_rectangle((x0, y0, x1, y1), 12, outline=(255, 196, 0), width=5)
    return img


def fmt(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def write_srt(captions, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, text, _) in enumerate(captions, 1):
            f.write(f"{i}\n{fmt(a)} --> {fmt(b)}\n{text}\n\n")
