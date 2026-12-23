"""studio — designer automations for the iOceane client pack.

  studio init <pack.zip|dir>          load a client pack; builds client profiles from the master brief
  studio clients [client]             list clients, or show one profile (palette, fonts, rules, open questions)
  studio new <client> <format> "hook" scaffold a brief (static | carousel | reel | linkedin | story)
  studio plan [--start YYYY-MM-DD]    scaffold the Day 1 static · Day 2 carousel · Day 3 reel cycle for every client
  studio check <brief.yaml>...        copy-only QC: freshness, banned phrases, labels, unconfirmed claims
  studio make <brief.yaml>...         render PNGs (+ reel animatic), caption, QC and spec sheet into work/out/
  studio used <client> "hook"         record a hook as used so it is never suggested or passed again
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

from . import caption as cap_mod
from . import pack as pk
from . import qc as qc_mod

WORK = pk.ROOT / "work"


def _slug(s, n=40):
    return re.sub(r"[^A-Za-z0-9]+", "", s.title())[:n] or "Untitled"


# ---------------------------------------------------------------- commands
def cmd_init(a):
    idx = pk.init(a.pack)
    ready = [c for c in idx["clients"].values() if c["ready"]]
    print(f"Loaded {len(ready)} client profiles from {idx['root']}")
    for c in idx["clients"].values():
        flag = "" if c["ready"] else "  (no brand data yet — skipped)"
        print(f"  {c['slug']:<18} {c['name']}{flag}")
    print("\nNext: studio clients <name>   ·   studio plan   ·   studio new <client> static \"Your hook\"")


def cmd_clients(a):
    idx = pk.load()
    if not a.client:
        for c in idx["clients"].values():
            print(f"{c['slug']:<18} {c['name']:<24} {'theme=' + c.get('theme', '-') if c['ready'] else 'not ready'}")
        return
    c = pk.find_client(idx, a.client)
    if not c["ready"]:
        print(f"{c['name']}: {c.get('note')}")
        return
    print(f"# {c['title']}\n{c['what']}\n")
    print("Colours: " + " · ".join(f"{x['hex']} {x['name']}{' (functional only)' if x['functional_only'] else ''}" for x in c["colours"]))
    print("Roles:   " + ", ".join(f"{k} {v}" for k, v in c["roles"].items() if v))
    print(f"Fonts:   display {c['fonts']['display']} · body {c['fonts']['body']} · labels {c['fonts']['label']}")
    print(f"Theme:   {c['theme']}   Voice: {c['voice']}   Logo dir: {c['assets_dir']}")
    print("Contact: " + cap_mod.contact_line(c))
    print("\nBanned phrases: " + ("; ".join(c["banned"]) or "—"))
    print("Required/advised: " + ("; ".join(c["required"]) or "—"))
    print(f"AI label: {c['ai_label']}   Disclaimer: {c['disclaimer'] or '—'}   VO fixes: {c['vo_replace'] or '—'}")
    print("\nRules:\n  - " + "\n  - ".join(c["rules"]))
    if c["confirm_items"]:
        print("\nStill to confirm:\n  - " + "\n  - ".join(c["confirm_items"]))
    print(f"\nAlready used ({len(c['used_hooks'])}):\n  - " + "\n  - ".join(c["used_hooks"]))


TEMPLATES = {
    "static": {
        "eyebrow": "TOPIC · CONTEXT", "headline": ["{hook} line one", "accent line two."],
        "subhead": "One sentence that earns the scroll-stop. Facts from the brief only.",
        "points": [{"label": "FACT", "text": "Point one"}, {"label": "FACT", "text": "Point two"},
                   {"label": "FACT", "text": "Point three"}, {"label": "FACT", "text": "Point four"}],
        "strip": ["Service", "Service", "Service"], "credentials": ["Credential", "Credential"],
    },
    "carousel": {
        "eyebrow": "SERIES NAME", "headline": ["{hook}", "accent line."], "subhead": "Why swiping is worth it.",
        "slides": [{"headline": "Slide title", "body": "One idea per slide, under 30 words."} for _ in range(6)],
        "end": {"headline": ["Save this.", "Send it to someone who needs it."], "body": "Soft CTA line."},
    },
    "reel": {
        "beats": [{"secs": 2, "text": ["{hook}"], "vo": "Hook said in the first two seconds."},
                  {"secs": 5, "text": ["Beat two"], "vo": "Voice-over for beat two."},
                  {"secs": 5, "text": ["Beat three"], "vo": "Voice-over for beat three."},
                  {"secs": 5, "text": ["Proof / fact"], "vo": "A fact from the brief."},
                  {"secs": 4, "text": ["CTA"], "vo": "The call to action."}],
    },
}
TEMPLATES["linkedin"] = dict(TEMPLATES["static"], size="linkedin", points=TEMPLATES["static"]["points"][:2])
TEMPLATES["story"] = dict(TEMPLATES["static"], size="story")


def scaffold(client, fmt, hook, date=None):
    body = json.loads(json.dumps(TEMPLATES[fmt]).replace("{hook}", hook or "Hook"))
    if hook:
        if "headline" in body:
            body["headline"] = [hook]
        if fmt == "reel":
            body["beats"][0]["text"] = [hook]
    b = {"client": client["slug"], "format": "static" if fmt in ("linkedin", "story") else fmt,
         "date": str(date or dt.date.today()), "concept": "What is the idea, and why is it new for this client?"}
    b.update(body)
    if client.get("theme") == "estate":
        b.pop("credentials", None)
    b["caption"] = {"hook": hook or "Caption hook", "body": "Two lines of value.", "close": "Question or save prompt.",
                    "hashtags": client.get("hashtags", [])}
    if client.get("wants_real_photos"):
        b["background"] = {"image": "path/to/real_photo.jpg", "ai": False}
    if any("boxed" in r.lower() for r in client["rules"]):
        b["boxed"] = True
    b["confirm"] = []
    return b


def write_brief(b, client, fmt, hook):
    d = WORK / "briefs"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{b['date']}_{client['slug']}_{fmt}_{_slug(hook or 'draft', 30)}.yaml"
    head = (f"# {client['name']} · {fmt}\n# Rules: " + " | ".join(client["rules"])[:600] + "\n"
            f"# Banned: {'; '.join(client['banned']) or '—'}\n"
            "# background: {image: file.jpg | asset:Folder/file.png, ai: true|false, kind: representative}\n")
    f.write_text(head + yaml.safe_dump(b, sort_keys=False, allow_unicode=True, width=110))
    return f


def cmd_new(a):
    idx = pk.load()
    c = pk.find_client(idx, a.client)
    b = scaffold(c, a.format, a.hook)
    f = write_brief(b, c, a.format, a.hook)
    if a.hook:
        _print_qc_quick(b, c, idx)
    print(f"Brief: {f}")


def cmd_plan(a):
    idx = pk.load()
    start = dt.date.fromisoformat(a.start) if a.start else dt.date.today() + dt.timedelta(days=1)
    for c in idx["clients"].values():
        if not c["ready"]:
            print(f"skip {c['name']}: no brand data")
            continue
        for i, fmt in enumerate(["static", "carousel", "reel"]):
            b = scaffold(c, fmt, None, start + dt.timedelta(days=i))
            f = write_brief(b, c, fmt, f"day{i + 1}")
            print(f"  {f.relative_to(pk.ROOT)}")
    print("\nFill each brief's hook and copy, then: studio check <brief>  →  studio make <brief>")


def _load_brief(path):
    p = Path(path)
    b = yaml.safe_load(p.read_text())
    return b, p.parent.resolve()


def _print_qc_quick(b, c, idx, report=None):
    caption = cap_mod.build(b, c)
    q = qc_mod.run(b, c, caption, idx["used_text"].get(c["slug"], ""), report)
    print(f"QC {q['score']}/100")
    for pts, why in q["deductions"]:
        print(f"  -{pts:<3} {why}")
    for n in q["notes"]:
        print(f"  note: {n}")
    return q, caption


def cmd_check(a):
    idx = pk.load()
    for path in a.briefs:
        b, _ = _load_brief(path)
        c = pk.find_client(idx, b["client"])
        print(f"\n== {path}")
        q, _ = _print_qc_quick(b, c, idx)
        print("Points to confirm:\n  - " + "\n  - ".join(q["confirm"]))


def cmd_make(a):
    from . import render as rd
    idx = pk.load()
    root = Path(idx["root"])
    for path in a.briefs:
        b, base = _load_brief(path)
        c = pk.find_client(idx, b["client"])
        if not c["ready"]:
            print(f"skip {path}: {c['name']} has no brand data")
            continue
        hook = b.get("headline") or (b.get("beats") or [{}])[0].get("text") or "untitled"
        hook = " ".join(hook) if isinstance(hook, list) else hook
        out = WORK / "out" / f"{b.get('date', dt.date.today())}_{_slug(c['name'], 20)}_{b['format']}_{_slug(hook, 32)}"
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        print(f"\n== {c['name']} · {b['format']} · {hook}")
        report = rd.render(b, c, base, root, out, scale=1 if b["format"] == "reel" else 2)
        report["contrast"] = qc_mod.contrast_pairs(report["colours"])
        for pg in report["pages"]:
            print(f"  {Path(pg['out']).name}  fit {pg['scale']:.0%}{'  OVERFLOW' if pg['overflow'] else ''}")
        if b["format"] == "reel":
            from . import reel as rl
            mp4, secs, engine = rl.build(b, c, [Path(p["out"]) for p in report["pages"]], out)
            report["vo_engine"] = engine
            print(f"  {mp4.name}  {secs:.1f}s  (VO: {engine})")
        caption = cap_mod.build(b, c)
        (out / "caption.txt").write_text(caption + "\n")
        q, _ = _print_qc_quick(b, c, idx, report)
        (out / "spec.md").write_text(spec_sheet(b, c, caption, q, report, out))
        (out / "qc.json").write_text(json.dumps(q, indent=2, ensure_ascii=False))
        shutil.copy(path, out / "brief.yaml")
        if a.contact_sheet and b["format"] == "carousel":
            contact_sheet(out)
        print(f"  → {out}")


def contact_sheet(out: Path):
    from PIL import Image
    pngs = sorted(p for p in out.glob("*.png") if p.name != "contact_sheet.png")
    if not pngs:
        return
    th = [Image.open(p).convert("RGB").resize((432, 540)) for p in pngs]
    cols = min(4, len(th))
    rows = (len(th) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 432 + (cols + 1) * 24, rows * 540 + (rows + 1) * 24), "#222")
    for i, t in enumerate(th):
        sheet.paste(t, (24 + (i % cols) * 456, 24 + (i // cols) * 564))
    sheet.save(out / "contact_sheet.png")


def spec_sheet(b, c, caption, q, report, out):
    f = c["fonts"]
    col = report["colours"]
    copy = []
    for k in ("eyebrow", "headline", "subhead", "points", "strip", "cta"):
        if b.get(k):
            v = b[k]
            if isinstance(v, list):
                v = " / ".join(x["text"] if isinstance(x, dict) else str(x) for x in v)
            copy.append(f"- **{k}:** {v}")
    for i, s in enumerate(b.get("slides", []), 2):
        h = s.get("headline", "")
        copy.append(f"- **slide {i}:** {' / '.join(h) if isinstance(h, list) else h} — {s.get('body', '')}")
    for i, s in enumerate(b.get("beats", []), 1):
        t = s.get("text", "")
        copy.append(f"- **beat {i} ({s.get('secs', '?')}s):** {' / '.join(t) if isinstance(t, list) else t} · VO: {s.get('vo', '—')}")
    ded = "\n".join(f"- −{p} {w}" for p, w in q["deductions"]) or "- none"
    files = "\n".join(f"- `{p.name}`" for p in sorted(out.iterdir()))
    return f"""# {c['name']} · {b['format']} · {b.get('date', '')}

## Concept
{b.get('concept', '—')}

## Copy
{chr(10).join(copy)}

## Colours and fonts
- Background {col['bg']} · Text {col['text']} · Accent {col['accent']} · Muted {col['muted']}{' · Box ' + col['box'] + ' · Pill ' + col['pill'] if b.get('theme', c['theme']) == 'estate' else ''}
- Display **{f['display']}** · Body **{f['body']}** · Labels **{f['label']}**
- Theme `{b.get('theme') or c['theme']}` · {'reel frames 1080×1920' if b['format'] == 'reel' else 'exported at 2× (2160×2700 for 4:5)'}

## Caption
```
{caption}
```

## QC: {q['score']}/100
Automatic checks only; every deduction is listed. Contrast is measured on flat brand colours, not over photos.
{ded}

**Human checks before sending (scripts cannot see these):**
{chr(10).join('- [ ] ' + h for h in q['human_checks']) or '- [ ] Visual review at 100%'}

{('**Voice-over:** ' + report['vo_engine'] + chr(10)) if report.get('vo_engine') else ''}
## Points to confirm
{chr(10).join('- ' + x for x in q['confirm'])}

## Files
{files}
"""


def cmd_used(a):
    idx = pk.load()
    c = pk.find_client(idx, a.client)
    ledger = pk.PACK_DIR / "_used_ledger.json"
    data = json.loads(ledger.read_text()) if ledger.exists() else {}
    data.setdefault(c["slug"], []).append(a.hook)
    ledger.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    pk.build_index(Path(idx["root"]))
    print(f"Recorded as used for {c['name']}: {a.hook}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="studio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("init"); s.add_argument("pack"); s.set_defaults(fn=cmd_init)
    s = sp.add_parser("clients"); s.add_argument("client", nargs="?"); s.set_defaults(fn=cmd_clients)
    s = sp.add_parser("new"); s.add_argument("client"); s.add_argument("format", choices=list(TEMPLATES))
    s.add_argument("hook", nargs="?"); s.set_defaults(fn=cmd_new)
    s = sp.add_parser("plan"); s.add_argument("--start"); s.set_defaults(fn=cmd_plan)
    s = sp.add_parser("check"); s.add_argument("briefs", nargs="+"); s.set_defaults(fn=cmd_check)
    s = sp.add_parser("make"); s.add_argument("briefs", nargs="+")
    s.add_argument("--no-contact-sheet", dest="contact_sheet", action="store_false"); s.set_defaults(fn=cmd_make)
    s = sp.add_parser("used"); s.add_argument("client"); s.add_argument("hook"); s.set_defaults(fn=cmd_used)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main(sys.argv[1:])
