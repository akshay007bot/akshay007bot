"""Load an iOceane client pack and turn the master brief into machine-usable client profiles.

Nothing about a client is hard-coded here: colours, fonts, contacts, rules, banned phrases,
labels and open questions are all parsed from 00_Client_Master_Brief.md, so a new brief
(or a new client added to it) is picked up by re-running `studio init`.
"""
from __future__ import annotations

import colorsys
import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT / "pack"
INDEX = PACK_DIR / "_index.json"

DARK_WORDS = {"black", "navy", "night", "graphite", "bg", "ink", "panel"}
LIGHT_WORDS = {"white", "ivory", "cream", "paper", "mist"}
NOT_ACCENT_WORDS = {"whatsapp", "skip-red", "red", "green"}


# ---------------------------------------------------------------- colour helpers
def hex_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(h: str) -> float:
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def saturation(h: str) -> float:
    """Chroma (max-min of RGB): near-whites and near-blacks score ~0, unlike HLS saturation."""
    rgb = hex_rgb(h)
    return max(rgb) - min(rgb)


# ---------------------------------------------------------------- brief parsing
def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _sections(md: str):
    parts = re.split(r"^## +\d+\.\s*", md, flags=re.M)
    return parts[1:]


def _fields(body: str):
    """'- **Key:** value' lines plus their indented sub-bullets -> {key: [lines]}"""
    fields, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"^- \*\*(.+?):\*\*\s*(.*)$", line)
        if m:
            cur = m.group(1).strip().lower()
            fields[cur] = [m.group(2).strip()] if m.group(2).strip() else []
            continue
        m = re.match(r"^\s{2,}- (.*)$", line)
        if m and cur:
            fields[cur].append(m.group(1).strip())
        elif line.startswith("- ") and cur:
            fields[cur].append(line[2:].strip())
    return fields


def _quotes(text: str):
    return re.findall(r'["“]([^"”]+)["”]', text)


def classify_quotes(rules: list[str]):
    """Sort quoted phrases in rule lines into banned / required / label / confirm."""
    out = {"banned": [], "required": [], "ai_label": None, "real_label": None,
           "disclaimer": None, "confirm": [], "vo_replace": {}}
    for rule in rules:
        # protect quotes, split into sentences, then look at the verb nearest each quote
        qs = []
        def keep(m):
            qs.append(m.group(1))
            return f" QQ{len(qs) - 1}QQ "
        masked = re.sub(r'["“]([^"”]+)["”]', keep, rule)
        for sent in re.split(r"(?<=[.;])\s+", masked):
            low = sent.lower()
            for m in re.finditer(r"QQ(\d+)QQ", sent):
                q = qs[int(m.group(1))]
                before = low[:m.start()]
                if "confirm" in low and not re.search(r"\b(no|never|don't)\b", before):
                    out["confirm"].append(q)
                    continue
                if re.search(r"label ai as\s*$", before.strip() + " ") or before.strip().endswith("label ai as"):
                    out["ai_label"] = q
                    continue
                if "label real places as" in before:
                    out["real_label"] = q
                    continue
                if "ai as" in before and "label" in before and "real" not in before:
                    out["ai_label"] = q
                    continue
                if before.strip().endswith("spell"):
                    tail = low[m.end():]
                    w = re.search(r"so (\w+)", tail)
                    if w:
                        out["vo_replace"][w.group(1).capitalize()] = q
                    continue
                # nearest governing keyword before the quote
                kws = [(k.start(), k.group(1)) for k in re.finditer(
                    r"\b(no|never|don't|avoid|say|use|add|label|spell)\b", before)]
                kw = kws[-1][1] if kws else ""
                if kw in ("no", "never", "don't", "avoid"):
                    out["banned"].append(q)
                elif kw == "add":
                    out["disclaimer"] = q
                elif kw in ("say", "use"):
                    if "voice-over" in low or "voice over" in low:
                        spaced = q
                        if " " in spaced:
                            out["vo_replace"][spaced.replace(" ", "")] = spaced
                    else:
                        out["required"].append(q)
    return out


def parse_colours(lines):
    text = " ".join(lines)
    cols, excluded = [], set()
    for sent in re.split(r"(?<=\.)\s+", text):
        hexes = re.findall(r"#[0-9A-Fa-f]{6}", sent)
        if "ONLY" in sent or "only" in sent.split():
            excluded.update(h.upper() for h in hexes)
    for m in re.finditer(r"(#[0-9A-Fa-f]{6})(?:\s+([A-Za-z][\w-]*(?:\s+green)?))?", text):
        h, name = m.group(1).upper(), (m.group(2) or "").lower()
        if name in {"and", "are", "is"}:
            name = ""
        if h not in [c["hex"] for c in cols]:
            cols.append({"hex": h, "name": name, "functional_only": h in excluded})
    return cols


def assign_roles(cols):
    usable = [c for c in cols if not c["functional_only"]]
    if not usable:
        return {}
    by_lum = sorted(usable, key=lambda c: luminance(c["hex"]))
    named_dark = sorted([c for c in usable if c["name"].split(" ")[0] in DARK_WORDS],
                        key=lambda c: (c["name"] != "bg", c["name"] in ("ink", "panel")))
    named_light = [c for c in usable if c["name"].split(" ")[0] in LIGHT_WORDS]
    bg = (named_dark[0] if named_dark else by_lum[0])["hex"]
    text = (named_light[0] if named_light else by_lum[-1])["hex"]
    if saturation(text) > 0.25:   # brand has no neutral light colour
        text = "#F4F6F8" if luminance(bg) < 0.2 else "#111111"
    candidates = [c for c in usable if c["hex"] not in (bg, text)
                  and not any(w in c["name"] for w in NOT_ACCENT_WORDS)]
    candidates.sort(key=lambda c: (saturation(c["hex"]) > 0.25, contrast(c["hex"], bg)), reverse=True)
    accent = candidates[0]["hex"] if candidates and saturation(candidates[0]["hex"]) > 0.25 else text
    mids = [c["hex"] for c in by_lum if c["hex"] not in (bg, text, accent)
            and not any(w in c["name"] for w in NOT_ACCENT_WORDS) and saturation(c["hex"]) < 0.6]
    muted = next((h for h in mids if contrast(h, bg) >= 4.5), None) or text
    panel = next((h for h in mids if contrast(h, bg) < 1.6), None)
    return {"bg": bg, "text": text, "accent": accent, "muted": muted, "panel": panel}


def parse_fonts(line: str):
    fonts = [f.strip() for f in re.split(r",|·", re.sub(r"\(.*?\)", "", line)) if f.strip()]
    mono = next((f for f in fonts if "mono" in f.lower()), None)
    rest = [f for f in fonts if f != mono]
    return {"display": rest[0] if rest else "Inter",
            "body": rest[1] if len(rest) > 1 else (rest[0] if rest else "Inter"),
            "extra": rest[2:], "label": mono or (rest[1] if len(rest) > 1 else "Inter"),
            "all": fonts}


def parse_contact(lines):
    text = " · ".join(lines)
    phones = re.findall(r"\+\d{2}[\d ]{8,13}\d", text)
    sites = [s for s in re.findall(r"\b[a-z0-9-]+\.(?:com\.au|com|in|org|net)\b", text)
             if "@" not in s]
    emails = re.findall(r"[\w.]+@[\w.-]+", text)
    no_mail = re.sub(r"[\w.]+@[\w.-]+", " ", text)
    sites = [s for s in dict.fromkeys(sites) if s in no_mail]
    whatsapp = re.search(r"WhatsApp\s+(\+[\d ]+\d)", text)
    dm = re.search(r"DM\s+['‘]([A-Z]+)['’]", text)
    cta = re.search(r"CTA:\s*([A-Z][A-Z ]+)", text)
    return {"phones": phones, "sites": sites, "emails": emails,
            "whatsapp": whatsapp.group(1) if whatsapp else None,
            "dm_word": dm.group(1) if dm else None,
            "cta": cta.group(1).strip() if cta else None, "raw": text}


STOP = set("the a an and or of in on for to is are be before after this that which needed posts "
           "price claim centre center names live domain training year allowed dog carousel".split())


def confirm_tokens(items):
    """Turn 'Confirm first' / 'Pending' items into phrases to flag when they appear in copy."""
    toks = []
    for it in items:
        toks += _quotes(it)
        toks += re.findall(r"₹[\d,]+", it)
        toks += re.findall(r"\b\d+-year\b", it)
        toks += re.findall(r"\b(?:19|20)\d{2}\b", it)
        toks += [w for w in re.findall(r"\b[A-Z][A-Za-z-]{2,}\b", it) if w.lower() not in STOP]
        if it.strip().lower().startswith("are ") or "?" in it:
            toks += [w for w in re.findall(r"\b[a-z]{4,}\b", it.split("?")[0]) if w not in STOP]
    seen, out = set(), []
    for t in toks:
        if t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
    return out


def parse_brief(md: str, pack: Path):
    clients = {}
    house = {"deliverable": [], "rules": []}
    head = md.split("\n## ")[0]
    house["deliverable"] = re.findall(r"^- (.+)$", head.split("**House rules:**")[0], flags=re.M)
    if "**House rules:**" in head:
        house["rules"] = re.findall(r"^- (.+)$", head.split("**House rules:**")[1], flags=re.M)
    cyc = re.search(r"Posting cycle.*?:\s*(.+)", head)
    house["cycle"] = cyc.group(1).strip() if cyc else ""

    assets_root = pack / "03_Brand_Assets"
    asset_dirs = [d for d in assets_root.iterdir() if d.is_dir()] if assets_root.exists() else []

    for sec in _sections(md):
        title = sec.splitlines()[0].strip()
        name = re.split(r"\s*[(·]", title)[0].strip()
        location = re.search(r"\(([^)]+)\)", title)
        f = _fields(sec)
        if not f.get("colours"):
            clients[slugify(name)] = {"slug": slugify(name), "name": name, "title": title,
                                      "ready": False, "note": sec.split("\n", 1)[1].strip()}
            continue
        rules = f.get("rules", [])
        q = classify_quotes(rules + f.get("style (match their feed)", []))
        cols = parse_colours(f.get("colours", []))
        contact = parse_contact(f.get("contact", []))
        slug = slugify(name)
        adir = next((d for d in asset_dirs if slug.startswith(slugify(d.name))), None)
        confirm_items = f.get("confirm first", []) + f.get("pending", [])
        loc_text = (location.group(1) if location else "") + " " + title
        voice_lang = "en-AU" if "Australia" in loc_text else "en-IN"
        male = any("male voice" in r.lower() for r in rules) or True  # house default: calm male VO
        clients[slug] = {
            "slug": slug, "name": name, "title": title, "ready": True,
            "what": " ".join(f.get("what", [])),
            "facts": f.get("facts", []),
            "colours": cols, "roles": assign_roles(cols),
            "fonts": parse_fonts(" ".join(f.get("fonts", ["Inter"]))),
            "contact": contact, "rules": rules,
            "style": f.get("style (match their feed)", []),
            "banned": q["banned"], "required": q["required"],
            "ai_label": q["ai_label"] or "AI-generated visual",
            "real_label": q["real_label"] or "Representative image",
            "disclaimer": q["disclaimer"],
            "rule_confirm_phrases": q["confirm"],
            "vo_replace": q["vo_replace"],
            "no_exclamation": any("no exclamation" in r.lower() for r in rules),
            "wants_real_photos": any("photo" in r.lower() and ("real" in r.lower() or "their" in r.lower()) for r in rules),
            "confirm_items": confirm_items,
            "confirm_tokens": confirm_tokens(confirm_items) + q["confirm"],
            "voice": ("en-AU-WilliamNeural" if voice_lang == "en-AU" else "en-IN-PrabhatNeural") if male
                     else "en-IN-NeerjaNeural",
            "assets_dir": str(adir) if adir else None,
            "theme": "estate" if f.get("style (match their feed)") else (
                "atelier" if any("monochrome" in r.lower() for r in rules) else "bold"),
        }
    return house, clients


# ---------------------------------------------------------------- used-content corpus
def used_corpus(pack: Path, clients: dict):
    """Collect every hook/line already used, per client, from 01 and 02 files."""
    per = {s: [] for s in clients}
    full_text = {s: "" for s in clients}

    def who(heading: str):
        h = slugify(heading)
        for s, c in clients.items():
            key = slugify(c["name"])
            if key and (key in h or h.startswith(key[:5])):
                return s
        return None

    used = pack / "01_Content_Already_Used.md"
    if used.exists():
        cur = None
        for line in used.read_text().splitlines():
            if line.startswith("## "):
                cur = who(line[3:])
            elif cur:
                per[cur] += _quotes(line)
                full_text[cur] += line + "\n"
    for f in sorted((pack / "02_Captions_and_Scripts").glob("*.md")):
        cur = None
        for line in f.read_text().splitlines():
            if line.startswith("## "):
                cur = who(line[3:])
                if cur:
                    per[cur] += _quotes(line)
            elif cur:
                full_text[cur] += line + "\n"
    # studio's own ledger of hooks delivered since the pack was made
    ledger = PACK_DIR / "_used_ledger.json"
    if ledger.exists():
        for s, hooks in json.loads(ledger.read_text()).items():
            per.setdefault(s, []).extend(hooks)
            full_text[s] = full_text.get(s, "") + "\n".join(hooks)
    hashtags = {s: _top_hashtags(t) for s, t in full_text.items()}
    return per, full_text, hashtags


def _top_hashtags(text: str, n=8):
    tags = [t for t in re.findall(r"#[A-Za-z0-9]*[A-Za-z][A-Za-z0-9]+", text)
            if not re.fullmatch(r"#[0-9A-Fa-f]{6}", t)]
    counts = {}
    for t in tags:
        counts[t] = counts.get(t, 0) + 1
    return [t for t, c in sorted(counts.items(), key=lambda kv: -kv[1]) if c >= 2][:n]


# ---------------------------------------------------------------- init / load
def init(zip_or_dir: str):
    src = Path(zip_or_dir)
    if PACK_DIR.exists():
        ledger = PACK_DIR / "_used_ledger.json"
        saved = ledger.read_text() if ledger.exists() else None
        shutil.rmtree(PACK_DIR)
    else:
        saved = None
    PACK_DIR.mkdir(parents=True)
    if src.suffix == ".zip":
        with zipfile.ZipFile(src) as z:
            for m in z.infolist():
                p = Path(m.filename)
                if p.is_absolute() or ".." in p.parts:
                    raise SystemExit(f"unsafe path in zip: {m.filename}")
            z.extractall(PACK_DIR)
    else:
        shutil.copytree(src, PACK_DIR, dirs_exist_ok=True)
    if saved:
        (PACK_DIR / "_used_ledger.json").write_text(saved)
    root = next((p.parent for p in PACK_DIR.rglob("00_Client_Master_Brief.md")), None)
    if not root:
        raise SystemExit("00_Client_Master_Brief.md not found in pack")
    return build_index(root)


def build_index(root: Path):
    house, clients = parse_brief((root / "00_Client_Master_Brief.md").read_text(), root)
    used, text, tags = used_corpus(root, clients)
    for s, c in clients.items():
        c["used_hooks"] = used.get(s, [])
        c["hashtags"] = tags.get(s, [])
    idx = {"root": str(root), "house": house, "clients": clients}
    INDEX.write_text(json.dumps(idx, indent=2, ensure_ascii=False))
    (PACK_DIR / "_used_text.json").write_text(json.dumps(text, ensure_ascii=False))
    return idx


def load():
    if not INDEX.exists():
        raise SystemExit("No pack loaded. Run: studio init <client_pack.zip>")
    idx = json.loads(INDEX.read_text())
    idx["used_text"] = json.loads((PACK_DIR / "_used_text.json").read_text())
    return idx


def find_client(idx, key: str):
    k = slugify(key)
    cl = idx["clients"]
    if k in cl:
        return cl[k]
    hits = [c for s, c in cl.items() if s.startswith(k) or k in s]
    if len(hits) == 1:
        return hits[0]
    raise SystemExit(f"client '{key}' not found or ambiguous. Known: {', '.join(cl)}")
