"""Motion reel: spec.yaml -> VO (Kokoro) -> music + SFX -> animated HTML -> frames -> mastered MP4 + QC sheet.

  python3 motion/build.py motion/reels/<spec>.yaml [--preview] [--reuse-audio]

Spec: client, out, voice, speed, bpm, mood, tag, fine, caption, scenes: [{type, vo, pause, ...scene fields}]
Scene types (see template.html): kinetic, chips, icons, count, merge, chat, card, image, cta.
"""
from __future__ import annotations

import argparse
import json
import re
import os
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from studio_lib import caption as cap_mod, pack as pk, qc as qc_mod, render as rd  # noqa: E402

CS = ROOT.parent / "case-study" / "lib"
VPY = "/opt/creator/venv/bin/python"
VENV = dict(os.environ, VIRTUAL_ENV="/opt/creator/venv", PATH="/opt/creator/venv/bin:" + os.environ["PATH"])

ap = argparse.ArgumentParser()
ap.add_argument("spec"); ap.add_argument("--preview", action="store_true"); ap.add_argument("--reuse-audio", action="store_true")
ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args()
spec = yaml.safe_load(open(a.spec))
idx = pk.load()
c = pk.find_client(idx, spec["client"])
OUT = ROOT / "work" / "motion" / spec["out"]
AU, FR = OUT / "audio", OUT / "frames"
for d in (AU, FR):
    d.mkdir(parents=True, exist_ok=True)

# ---- 1. voice
scenes = spec["scenes"]
if spec.get("silent"):   # no voice-over: scene timing from each scene's `dur`
    cum, marks = 0.0, []
    for sc in scenes:
        marks.append({"start": round(cum + .12, 3), "end": round(cum + sc["dur"] * .6, 3), "text": " ".join(sc.get("h", []))}); cum += sc["dur"]
    spec["tail"] = round(cum - marks[-1]["end"], 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(cum), str(AU / "vo_clean.wav")], check=True)
    (AU / "marks.json").write_text(json.dumps(marks)); (AU / "words.json").write_text("[]")
    for sc in scenes: sc.setdefault("vo", "")
elif not (a.reuse_audio and (AU / "marks.json").exists()):
    from studio_lib.reel import vo_text
    lines = [[vo_text(s["vo"], c), s.get("pause", .35)] for s in scenes]
    (AU / "lines.json").write_text(json.dumps(lines))
    subprocess.run([VPY, str(HERE / "voice.py"), str(AU / "lines.json"), str(AU), spec.get("voice", "am_michael"),
                    str(spec.get("speed", 1.05)), str(spec.get("bass", 2.5))], check=True, env=VENV)
marks = json.loads((AU / "marks.json").read_text())
words = json.loads((AU / "words.json").read_text())
# captions: the script's own words (correct spelling), timed by Whisper where counts match, else by length
def align(words, marks, scenes):
    out = []
    for m, sc in zip(marks, scenes):
        toks = (sc.get("cap") or sc["vo"]).split()
        ws = [w for w in words if m["start"] - .15 <= (w["s"] + w["e"]) / 2 <= m["end"] + .15]
        if not toks: continue
        if len(ws) == len(toks):
            out += [{"w": t, "s": w["s"], "e": w["e"]} for t, w in zip(toks, ws)]
        else:
            L = sum(len(t) + 1 for t in toks); x = m["start"]
            for t in toks:
                d = (m["end"] - m["start"]) * (len(t) + 1) / L
                out.append({"w": t, "s": round(x, 2), "e": round(x + d, 2)}); x += d
    return out
words = align(words, marks, scenes)
tail = spec.get("tail", 2.2)
DUR = round(marks[-1]["end"] + tail, 2)
for i, s in enumerate(scenes):
    s["t0"] = 0 if i == 0 else round(marks[i]["start"] - .12, 3)
    s["speakEnd"] = marks[i]["end"]
for i, s in enumerate(scenes):
    s["t1"] = scenes[i + 1]["t0"] if i + 1 < len(scenes) else DUR
print(f"duration {DUR}s")

# ---- 2. music + sfx
if not (a.reuse_audio and (AU / "music.wav").exists()):
    hits = spec.get("hits") or ([0.05] + [scenes[i]["t0"] for i, x in enumerate(scenes) if x.get("hit")] if any(x.get("hit") for x in scenes) else [0.05, scenes[1]["t0"], scenes[-1]["t0"]])
    subprocess.run([VPY, str(HERE / "music.py"), str(AU / "music.wav"), "--dur", str(DUR), "--bpm", str(spec.get("bpm", 100)),
                    "--mood", spec.get("mood", "dark"), "--drop", str(scenes[1]["t0"]),
                    "--hits", ",".join(f"{h:.2f}" for h in hits),
                    "--whoosh", ",".join(f"{s['t0']:.2f}" for s in scenes[1:])], check=True, env=VENV)

# ---- 3. page
theme = spec.get("theme") or c["theme"]
col = rd.theme_colours(c, theme)
col.pop("check", None)
fonts = c["fonts"]
font_css = rd.font_face_css([fonts["display"], fonts["body"], fonts["label"]], c.get("assets_dir"))
root = Path(idx["root"])
IMG = HERE / "img"
for s in scenes:
    if s.get("type") == "kinetic" and spec.get("kinsize"):
        s.setdefault("size", spec["kinsize"])
    for k in ("src", "bg", "card", "photo"):
        v = s.get(k, "")
        if v.startswith("asset:"):
            s[k] = "file://" + str(root / "03_Brand_Assets" / v[6:])
        elif v.startswith("img:"):
            s[k] = "file://" + str(IMG / v[4:])
data = {"colors": col, "fonts": fonts, "theme": theme, "logo": rd.pick_logo(c, col["bg"]), "tag": spec.get("tag", ""),
        "fine": spec.get("fine", ""), "dur": DUR, "overlay": spec.get("overlay", "dark"), "ailabel": spec.get("ailabel", "AI-generated visual"), "words": words,
        "look": spec.get("look", c["slug"]), "adir": "file://" + str(root / "03_Brand_Assets"), "img": "file://" + str(IMG),
        "total": sum(1 for s in scenes if s.get("num")),
        "scenes": [{k: v for k, v in s.items() if k not in ("vo", "pause", "cap")} for s in scenes]}
html = (HERE / (spec.get("template", "template") + ".html")).read_text().replace("<!--FONTS-->", font_css).replace("/*DATA*/{}", json.dumps(data))
page = OUT / "index.html"
page.write_text(html)

# ---- 4. preview sheet
pts = [round((s["t0"] + s["t1"]) / 2 + .3, 2) for s in scenes]
PV = OUT / "preview"
PV.mkdir(exist_ok=True)
for f in PV.glob("*.jpg"):
    f.unlink()
subprocess.run(["node", str(CS / "render.js"), str(page), str(PV), "preview", ",".join(map(str, pts))], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", str(PV / "p_*.jpg"), "-vf",
                f"scale=270:-1,tile={len(pts)}x1", "-frames:v", "1", "-update", "1", str(OUT / "preview_sheet.jpg")], check=True)
if a.preview:
    print("preview:", OUT / "preview_sheet.jpg")
    sys.exit()

# ---- 5. frames (parallel) + finish
N = int(DUR * a.fps); P = 4; q = -(-N // P)
for f in FR.glob("*.jpg"):
    f.unlink()
procs = [subprocess.Popen(["node", str(CS / "render.js"), str(page), str(FR), "frames", str(i * q), str(min(N, (i + 1) * q)), str(a.fps)])
         for i in range(P)]
if any(p.wait() for p in procs):
    sys.exit("frame render failed")
mp4 = OUT / f"{spec['out']}.mp4"
subprocess.run(["bash", str(CS / "finish.sh"), str(FR), str(AU / "vo_clean.wav"), str(AU / "music.wav"), str(mp4), str(DUR), str(a.fps)], check=True)

# ---- 6. caption + QC + spec
brief = {"client": c["slug"], "format": "reel", "headline": scenes[0].get("text") or scenes[0].get("h", [""]),
         "beats": [{"text": s.get("text", s.get("h", s.get("vo"))), "vo": s["vo"]} for s in scenes], "caption": spec["caption"],
         "confirm": spec.get("confirm", [])}
caption = cap_mod.build(brief, c)
own = qc_mod.headline_text(brief)
c["used_hooks"] = [h for h in c.get("used_hooks", []) if qc_mod.norm(h) != qc_mod.norm(own)]   # don't match itself
q = qc_mod.run(brief, c, caption, re.sub(re.escape(own.rstrip(".!? ")), " ", idx["used_text"].get(c["slug"], ""), flags=re.I), None)
(OUT / "caption.txt").write_text(caption + "\n")
vo = "\n".join(f"{m['start']:5.1f}s  {m['text']}" for m in marks)
(OUT / "spec.md").write_text(f"""# {c['name']} · motion reel · {spec.get('date', '')}

**Concept:** {spec.get('concept', '')}

**Length:** {DUR}s · 1080×1920 · 30 fps · -14 LUFS · {'no voice-over' if spec.get('silent') else ('voice ' + spec.get('voice', 'am_michael') + (' (Microsoft neural via Edge-TTS)' if 'Neural' in spec.get('voice', '') else ' Kokoro (offline)'))} · original synthesised music ({spec.get('mood')}) + whooshes/hits
**Colours:** bg {col['bg']} · text {col['text']} · accent {col['accent']} · **Fonts:** {fonts['display']} / {fonts['body']} / {fonts['label']}

## {'On-screen timing' if spec.get('silent') else 'VO'}
```
{vo}
```

## Caption
```
{caption}
```

## QC (copy): {q['score']}/100
{chr(10).join(f'- −{p} {w}' for p, w in q['deductions']) or '- no automatic deductions'}

Human checks:
{chr(10).join('- [ ] ' + h for h in q['human_checks'])}

## Points to confirm
{chr(10).join('- ' + x for x in q['confirm'])}
""")
print("done:", mp4, f"QC {q['score']}/100")
