"""Brief -> branded HTML pages -> 2x PNGs (via Playwright/Chromium), with fonts and logo picked automatically."""
from __future__ import annotations

import colorsys
import json
import re
import subprocess
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .pack import PACK_DIR, ROOT, contrast, hex_rgb, luminance, saturation

ENV = Environment(loader=FileSystemLoader(str(ROOT / "templates")), autoescape=True)
FONT_CACHE = PACK_DIR / "_fonts"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

SIZES = {"static": (1080, 1350), "carousel": (1080, 1350), "reel": (1080, 1920), "story": (1080, 1920),
         "linkedin": (1200, 627), "square": (1080, 1080)}


# ---------------------------------------------------------------- colours
def mix(a: str, b: str, t: float) -> str:
    ra, rb = hex_rgb(a), hex_rgb(b)
    return "#" + "".join(f"{round((x * (1 - t) + y * t) * 255):02X}" for x, y in zip(ra, rb))


def hue(h):
    return colorsys.rgb_to_hls(*hex_rgb(h))[0] * 360


def theme_colours(client: dict, theme: str):
    r = dict(client["roles"])
    usable = [c["hex"] for c in client["colours"] if not c["functional_only"]]
    if theme == "estate":
        bg = max(usable, key=luminance)
        text = min(usable, key=luminance)
        sat = [h for h in usable if h not in (bg, text) and saturation(h) > 0.1]
        box = next((h for h in sat if hue(h) < 30 or hue(h) > 340), r["accent"])
        accent2 = next((h for h in sat if 30 <= hue(h) < 55 and h != box), box)
        rest = [h for h in sat if h not in (box, accent2)]
        pill = min(rest, key=luminance) if rest else text
        accent = max([h for h in rest if h != pill] or [pill], key=saturation)
        c = {"bg": bg, "text": text, "accent": accent, "muted": mix(text, bg, .35), "panel": bg,
             "line": mix(text, bg, .8), "accent2": accent2, "box": box, "pill": pill}
    else:
        bg, text, accent = r["bg"], r["text"], r["accent"]
        muted = r["muted"] if (r["muted"] and r["muted"] != text and contrast(r["muted"], bg) >= 4.5) \
            else mix(text, bg, .32)
        panel = r["panel"] or mix(bg, text, .06)
        c = {"bg": bg, "text": text, "accent": accent, "muted": muted, "panel": panel,
             "line": mix(bg, accent, .28) if accent != text else mix(bg, text, .18),
             "accent2": accent, "box": accent, "pill": accent}
    c["check"] = [(c["text"], c["bg"], 4.5), (c["accent"], c["bg"], 3.0), (c["muted"], c["bg"], 4.5)]
    if theme == "estate":
        c["check"].append(("#FFFFFF", c["box"], 3.0))
    elif c["accent"] != c["text"]:
        c["check"].append((c["bg"], c["accent"], 3.0))
    return c


# ---------------------------------------------------------------- fonts
def _curl(url, out=None):
    cmd = ["curl", "-sSfL", "--max-time", "30", "-A", UA, url]
    if out:
        cmd += ["-o", str(out)]
    p = subprocess.run(cmd, capture_output=True, text=out is None)
    return p.stdout if p.returncode == 0 and not out else (p.returncode == 0)


def font_face_css(families: list[str], assets_dir: str | None) -> str:
    FONT_CACHE.mkdir(parents=True, exist_ok=True)
    css = []
    for fam in dict.fromkeys(families):
        key = re.sub(r"\W", "", fam).lower()
        local = []
        if assets_dir:
            for f in Path(assets_dir).rglob("*"):
                if f.suffix.lower() in (".ttf", ".otf", ".woff2") and re.sub(r"\W", "", f.stem).lower().startswith(key):
                    local.append(f)
        if local:
            for f in local:
                ital = "italic" if "italic" in f.stem.lower() else "normal"
                w = "100 900" if "variable" in f.stem.lower() else "400"
                css.append(f"@font-face{{font-family:'{fam}';src:url('file://{f}');font-weight:{w};font-style:{ital}}}")
            continue
        cached = FONT_CACHE / f"{key}.css"
        if not cached.exists():
            q = fam.replace(" ", "+")
            text = None
            for spec in (":ital,wght@0,300..900;1,300..900", ":wght@300..900", ":ital,wght@0,400;0,700;1,400",
                         ":wght@400;700", ""):
                text = _curl(f"https://fonts.googleapis.com/css2?family={q}{spec}&display=swap")
                if text:
                    break
            if not text:
                print(f"  ! font '{fam}' could not be fetched; falling back to system font")
                continue
            for i, u in enumerate(dict.fromkeys(re.findall(r"url\((https://[^)]+)\)", text))):
                dest = FONT_CACHE / f"{key}_{i}.woff2"
                if not dest.exists():
                    _curl(u, dest)
                text = text.replace(u, f"file://{dest}")
            cached.write_text(text)
        css.append(cached.read_text())
    return "<style>" + "\n".join(css) + "</style>"


# ---------------------------------------------------------------- logo
def _visible_lum(path: Path):
    if path.suffix.lower() == ".svg":
        fills = re.findall(r'fill="(#[0-9A-Fa-f]{6})"', path.read_text())
        return sum(luminance(f) for f in fills) / len(fills) if fills else 0.5
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    im.thumbnail((200, 200))
    px = [p for p in im.getdata() if p[3] > 128]
    if not px or len(px) > 0.97 * im.width * im.height:      # opaque photos/maps are not logos
        return None
    return sum(luminance("#%02x%02x%02x" % p[:3]) for p in px) / len(px)


def pick_logo(client: dict, bg: str):
    d = client.get("assets_dir")
    if not d:
        return None
    best, best_key = None, None
    for f in Path(d).rglob("*"):
        if f.suffix.lower() not in (".png", ".svg") or "palette" in f.stem.lower():
            continue
        lum = _visible_lum(f)
        if lum is None:
            continue
        diff = abs(lum - luminance(bg))
        n = f.stem.lower()
        pri = 3 if "horizontal" in n else 2 if ("mark" in n or "logo" in n) else 1
        pri -= 1 if "icon" in n else 0
        key = (diff > 0.3, pri, f.suffix == ".png", diff)
        if best_key is None or key > best_key:
            best, best_key = f, key
    return f"file://{best}" if best else None


# ---------------------------------------------------------------- pages
def _img(spec, base: Path, pack_root: Path):
    if not isinstance(spec, dict) or not spec.get("image"):
        return None
    p = spec["image"]
    if p.startswith("asset:"):
        f = pack_root / "03_Brand_Assets" / p[6:]
    else:
        f = (base / p).resolve()
    if not f.exists():
        raise SystemExit(f"image not found: {f}")
    return f"file://{f}"


def _lines(h):
    if not h:
        return []
    return h if isinstance(h, list) else [h]


def _points(pts):
    out = []
    for i, p in enumerate(pts or [], 1):
        out.append(p if isinstance(p, dict) else {"text": p})
    return out


def footer_contact(client):
    c = client["contact"]
    parts = []
    if c.get("dm_word"):
        parts.append(f"DM ‘{c['dm_word']}’")
    parts += c["phones"][:1] + c["sites"][:1]
    return " · ".join(parts)


def labels_for(spec, client, brief):
    out = []
    if isinstance(spec, dict):
        if spec.get("ai"):
            out.append(client["ai_label"])
        if spec.get("kind") == "representative":
            out.append(client["real_label"])
    return out


def build_pages(brief: dict, client: dict, base: Path, pack_root: Path):
    fmt = brief.get("format", "static")
    theme = brief.get("theme") or client["theme"]
    W, H = SIZES.get(brief.get("size", fmt), SIZES["static"])
    col = theme_colours(client, theme)
    logo = pick_logo(client, col["bg"])
    common = dict(theme=theme, c=col, W=W, H=H, logo=logo, wordmark=client["name"].upper(),
                  contact=brief.get("contact") or footer_contact(client), cred=brief.get("credentials", []),
                  boxed=brief.get("boxed", False))
    fine_base = list(brief.get("fine", [])) if isinstance(brief.get("fine"), list) else (
        [brief["fine"]] if brief.get("fine") else [])
    if client.get("disclaimer") and brief.get("disclaimer", True):
        fine_base.append(client["disclaimer"])
    pages = []

    def page(name, kind, spec, **kw):
        bg = spec.get("background") if isinstance(spec, dict) else None
        labs = labels_for(bg, client, brief)
        d = dict(common, kind=kind, bg_img=_img(bg, base, pack_root), name=name,
                 label_tag=labs[0] if labs else None,
                 fine=" · ".join(dict.fromkeys(fine_base + labs)), **{"h1size": 104, **kw})
        pages.append(d)

    if fmt == "static" or fmt in ("linkedin", "square", "story"):
        page("static", "static", brief, eyebrow=brief.get("eyebrow"), lines=_lines(brief.get("headline")),
             sub=brief.get("subhead"), points=_points(brief.get("points")), strip=brief.get("strip"),
             cta=brief.get("cta"), h1size=brief.get("h1size", 112))
    elif fmt == "carousel":
        slides = brief.get("slides", [])
        n = len(slides) + 2
        page("01_cover", "cover", brief, eyebrow=brief.get("eyebrow"), lines=_lines(brief.get("headline")),
             sub=brief.get("subhead"), swipe=brief.get("swipe", "Swipe →"), pager=f"01 / {n:02d}",
             h1size=brief.get("h1size", 124))
        for i, s in enumerate(slides, 2):
            page(f"{i:02d}", "item", s, eyebrow=s.get("eyebrow", brief.get("eyebrow")),
                 num=s.get("num", f"{i - 1:02d}" if brief.get("numbered", True) else None),
                 lines=_lines(s.get("headline")), sub=s.get("body"), points=_points(s.get("points")),
                 pager=f"{i:02d} / {n:02d}", h1size=s.get("h1size", 84))
        end = brief.get("end", {})
        page(f"{n:02d}_cta", "cta", end, eyebrow=end.get("eyebrow", brief.get("eyebrow")),
             lines=_lines(end.get("headline") or ["Save this.", "Share it with your team."]),
             sub=end.get("body"), cta=end.get("cta") or brief.get("cta") or client["contact"].get("cta"),
             strip=end.get("strip") or brief.get("strip"), pager=f"{n:02d} / {n:02d}", h1size=96)
    elif fmt == "reel":
        common["W"], common["H"] = SIZES["reel"]
        for i, b in enumerate(brief.get("beats", []), 1):
            page(f"beat{i:02d}", "beat", b, lines=_lines(b.get("text")), h1size=86)
    return pages, col


def render(brief: dict, client: dict, base: Path, pack_root: Path, out_dir: Path, scale=2):
    pages, col = build_pages(brief, client, base, pack_root)
    f = client["fonts"]
    fonts = [f["display"], f["body"], f["label"]]
    font_css = font_face_css(fonts, client.get("assets_dir"))
    tpl = ENV.get_template("page.html.j2")
    tmp = Path(tempfile.mkdtemp(prefix="studio_"))
    job = {"scale": scale, "pages": []}
    for p in pages:
        html = tmp / f"{p['name']}.html"
        html.write_text(tpl.render(f=f, font_css=font_css, **p))
        job["pages"].append({"name": p["name"], "html": str(html), "w": p["W"], "h": p["H"],
                             "out": str(out_dir / f"{p['name']}.png")})
    (tmp / "job.json").write_text(json.dumps(job))
    out = subprocess.run(["node", str(ROOT / "studio_lib" / "render.js"), str(tmp / "job.json")],
                         capture_output=True, text=True)
    if out.returncode:
        raise SystemExit("render failed:\n" + out.stderr[-2000:])
    report = {"pages": json.loads(out.stdout), "colours": col, "html_dir": str(tmp)}
    return report
