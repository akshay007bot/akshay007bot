"""Honest, rule-driven QC. Every deduction is listed with its reason; nothing is rounded up."""
from __future__ import annotations

import re

from .pack import contrast

GENERIC_HYPE = ["best in", "#1", "number one", "guaranteed results", "world-class", "100%"]


def norm(s: str) -> str:
    s = re.sub(r"#\w+", " ", s.lower().replace("’", "").replace("'", "").replace("&", " and "))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9₹]+", " ", s)).strip()


def ngrams(text: str, n=4):
    """4-word phrases, counted per line so list items never join into false phrases."""
    out = set()
    for line in re.split(r"[\n·|]", text):
        w = norm(line).split()
        out |= {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}
    return out


def all_copy(brief: dict) -> str:
    """Every on-design string (not the caption)."""
    out = []
    def walk(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ("caption", "image", "background", "confirm", "concept", "client", "format",
                             "theme", "vo", "secs", "out", "ai", "kind"):
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(brief)
    return "\n".join(out)


def headline_text(brief):
    h = brief.get("headline", "")
    return " ".join(h) if isinstance(h, list) else str(h)


def run(brief: dict, client: dict, caption: str, used_text: str, render_report: dict | None = None):
    ded, notes, confirm, human = [], [], [], []

    def take(pts, why):
        ded.append((pts, why))

    design = all_copy(brief)
    everything = design + "\n" + caption
    low = everything.lower()
    hook = headline_text(brief)

    # 1 freshness
    nh = norm(hook)
    for u in client.get("used_hooks", []):
        nu = norm(u)
        if nh and (nh == nu or (len(nu) > 12 and (nu in nh or nh in nu))):
            take(25, f'Hook repeats used content: "{u}"')
            break
    allow = set()
    for p in client["contact"]["phones"] + client["contact"]["sites"]:
        allow |= ngrams(p)
    if client["contact"].get("dm_word"):
        allow |= ngrams(f"DM {client['contact']['dm_word']} to book your site visit")
    for r in client.get("required", []) + client.get("facts", []) + [client.get("what", ""), client.get("disclaimer") or ""]:
        allow |= ngrams(r)   # brief facts may repeat; hooks and phrasing may not
    for name in [client["name"]] + list(client.get("vo_replace", {}).values()):
        allow |= {g for g in ngrams(used_text) if norm(name) in g or g in norm(name)}
    fact_nums = set(re.findall(r"\d[\d,.]*", " ".join(client.get("facts", []))))
    fact_nums = {norm(n).split()[-1] for n in fact_nums if norm(n)}
    used_ng = {g for g in ngrams(used_text) - allow if not (set(g.split()) & fact_nums)}
    rep_h = sorted(ngrams(hook) & used_ng)
    if rep_h:
        take(min(16, 8 * len(rep_h)), f"Hook shares phrases with earlier posts: {', '.join(rep_h[:3])}")
    from .caption import contact_line
    body = caption.replace(contact_line(client), " ")
    rep_c = sorted((ngrams(design + ' ' + body) & used_ng) - set(rep_h))
    if rep_c:
        take(min(10, 2 * len(rep_c)), f"{len(rep_c)} repeated 4-word phrase(s): " + ", ".join(f"“{x}”" for x in rep_c[:4]))

    # 2 banned phrases
    for b in client.get("banned", []):
        if norm(b) and norm(b) in norm(everything):
            take(15, f'Banned by client rules: "{b}"')
    for h in GENERIC_HYPE:
        if h in low:
            take(5, f'Unprovable hype: "{h}"')

    # 3 required phrases & contact
    for r in client.get("required", []):
        if norm(r) not in norm(everything):
            notes.append(f'Client asks to say "{r}" — not used (fine if off-topic)')
    for p in client["contact"]["phones"][:1] + client["contact"]["sites"][:1]:
        if p not in caption:
            take(5, f"Caption is missing contact: {p}")

    # 4 labels / disclaimers
    imgs = [brief.get("background") or {}] + [s.get("background") or {} for s in brief.get("slides", [])] \
        + [b.get("background") or {} for b in brief.get("beats", [])]
    if any(i.get("ai") for i in imgs if isinstance(i, dict)):
        if client["ai_label"].lower() not in low:
            take(15, f'AI visual without the label "{client["ai_label"]}"')
    if client.get("disclaimer") and brief.get("disclaimer", True):
        if client["disclaimer"].lower() not in low:
            take(10, f'Missing disclaimer "{client["disclaimer"]}"')
    if client.get("wants_real_photos") and not any(i.get("image") for i in imgs if isinstance(i, dict)):
        take(5, "Client prefers real photos; none supplied")

    # 5 voice
    if client.get("no_exclamation"):
        n = everything.count("!")
        if n:
            take(min(10, 5 * n), f"{n} exclamation mark(s): client voice forbids them")

    # 6 unconfirmed claims
    for t in client.get("confirm_tokens", []):
        pat = r"(?<![\w₹])" + re.escape(t.lower()) + r"(?!\w)"
        if re.search(pat, low):
            item = next((c for c in client["confirm_items"] if t.lower() in c.lower()), t)
            confirm.append(f"Uses “{t}”, still unconfirmed: {item}")
            take(5, f"Unconfirmed claim used: {t}")

    # 7 caption hygiene
    if len(caption) > 2200:
        take(10, f"Caption is {len(caption)} chars (Instagram max 2,200)")
    tags = re.findall(r"#\w+", caption)
    if len(tags) > 15:
        take(3, f"{len(tags)} hashtags; keep to 15 or fewer")

    # 8 design checks from the renderer
    r = render_report or {}
    for pair in r.get("contrast", []):
        if pair["ratio"] < pair["min"]:
            take(5, f'Low contrast {pair["fg"]} on {pair["bg"]} ({pair["ratio"]:.1f}:1, needs {pair["min"]})')
    for page in r.get("pages", []):
        if page.get("overflow"):
            take(10, f'{page["name"]}: text still overflows after auto-fit')
        elif page.get("scale", 1) < 0.85:
            take(3, f'{page["name"]}: text auto-shrunk to {page["scale"]:.0%}; consider cutting copy')

    # human checklist = unquoted client rules that a script cannot verify
    for rule in client.get("rules", []):
        if re.match(r"(?i)\s*(no|never|use|single|label|don't|people|unbadged|monochrome|70/30)", rule):
            human.append(rule)

    score = max(0, 100 - sum(p for p, _ in ded))
    confirm += [f"Brief: {c}" for c in brief.get("confirm", [])]
    if len(confirm) < 2:
        confirm.append("Client sign-off on final copy and visuals")
    if len(confirm) < 2:
        confirm.append("Posting date/time against the Day 1 static · Day 2 carousel · Day 3 reel cycle")
    return {"score": score, "deductions": ded, "notes": notes,
            "confirm": confirm[:4], "human_checks": human}


def contrast_pairs(theme_colors: dict):
    pairs = []
    for fg, bg, mn in theme_colors.get("check", []):
        pairs.append({"fg": fg, "bg": bg, "ratio": contrast(fg, bg), "min": mn})
    return pairs
