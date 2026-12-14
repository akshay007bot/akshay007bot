"""Decides what reaches the owner's phone.

severity:
  routine  -> logged silently (never sent)
  warning  -> sent once per key
  critical -> sent once per key, marked 🚨
Approvals are sent with buttons and recorded; deciding only records the decision
and runs a *non-financial* follow-up (status change, note). No button can pay.
"""
import html
import logging
import time

log = logging.getLogger("notify")

ICON = {"warning": "⚠️", "critical": "🚨", "info": "ℹ️"}


def esc(s):
    return html.escape(str(s or ""))


class Notifier:
    def __init__(self, db, tg):
        self.db = db
        self.tg = tg

    def event(self, key, severity, title, body="", kind="general"):
        """Record an event. Returns True if it was new (and sent, when not routine)."""
        cur = self.db.x("INSERT OR IGNORE INTO events(key,kind,severity,title,body,created) "
                        "VALUES(?,?,?,?,?,?)", (key, kind, severity, title, body, time.time()))
        if cur.rowcount == 0:
            return False  # duplicate -> no second notification
        log.info("[%s] %s %s", severity, title, body[:200])
        if severity in ("warning", "critical", "info"):
            text = f"{ICON[severity]} <b>{esc(title)}</b>"
            if body:
                text += f"\n{esc(body)}"
            try:
                self.tg.send(text)
                self.db.x("UPDATE events SET notified=1 WHERE key=?", (key,))
            except Exception:
                log.exception("could not send alert")
        return True

    def approval(self, key, kind, ref, title, body, approve="✅ Approve", reject="❌ Reject"):
        cur = self.db.x("INSERT OR IGNORE INTO approvals(key,kind,ref,title,body,created) "
                        "VALUES(?,?,?,?,?,?)", (key, kind, str(ref), title, body, time.time()))
        if cur.rowcount == 0:
            return None
        aid = cur.lastrowid
        text = f"🟡 <b>Approval needed: {esc(title)}</b>\n{esc(body)}"
        try:
            msg = self.tg.send(text, buttons=[[(approve, f"a:{aid}:yes"), (reject, f"a:{aid}:no")]])
            if msg:
                self.db.x("UPDATE approvals SET tg_message_id=? WHERE id=?", (msg["message_id"], aid))
        except Exception:
            log.exception("could not send approval")
        return aid
