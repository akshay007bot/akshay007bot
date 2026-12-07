"""Build a ready-to-paste caption from the brief plus the client's contact, labels and hashtags."""
from __future__ import annotations


def contact_line(client: dict) -> str:
    c = client["contact"]
    parts = []
    if c.get("dm_word"):
        parts.append(f"DM ‘{c['dm_word']}’ to book your site visit")
    if c.get("whatsapp"):
        parts.append(f"💬 WhatsApp {c['whatsapp']}")
    for p in c["phones"]:
        if p != c.get("whatsapp"):
            parts.append(("📞 " if not c.get("dm_word") else "") + p)
    parts += c["sites"][:1]
    return " · ".join(parts)


def build(brief: dict, client: dict) -> str:
    cap = brief.get("caption") or {}
    if isinstance(cap, str):
        return cap.strip()
    head = brief.get("headline", "")
    head = " ".join(head) if isinstance(head, list) else head
    lines = [cap.get("hook") or head]
    if cap.get("body"):
        lines.append(cap["body"].strip())
    bullets = cap.get("bullets")
    if bullets is None:
        bullets = [p["text"] if isinstance(p, dict) else p for p in brief.get("points", [])]
    marker = cap.get("bullet", "✅" if not client.get("no_exclamation") else "—")
    if bullets:
        lines.append("\n".join(f"{marker} {b}" for b in bullets))
    if cap.get("close"):
        lines.append(cap["close"].strip())
    cta = cap.get("cta") or brief.get("cta") or client["contact"].get("cta")
    contact = contact_line(client)
    if cta and cta.lower() not in contact.lower():
        lines.append(cta)
    lines.append(contact)
    foot = []
    if client.get("disclaimer") and brief.get("disclaimer", True):
        foot.append(client["disclaimer"] + ".")
    if _has_ai(brief):
        foot.append(client["ai_label"] + ".")
    if foot:
        lines.append(" ".join(foot))
    tags = cap.get("hashtags") or client.get("hashtags", [])
    if tags:
        lines.append(" ".join(tags))
    return "\n\n".join(l for l in lines if l)


def _has_ai(brief):
    items = [brief.get("background")] + [s.get("background") for s in brief.get("slides", [])] \
        + [b.get("background") for b in brief.get("beats", [])]
    return any(isinstance(i, dict) and i.get("ai") for i in items)
