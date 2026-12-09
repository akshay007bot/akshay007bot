"""Telegram command centre. Only the owner's Telegram account is obeyed."""
import json
import logging
import time

from .notify import esc

log = logging.getLogger("bot")

HELP = """<b>Rasoiware control panel</b>
/status – is everything running?
/orders – recent orders and what needs shipping
/alerts – recent problems
/profit – money summary (this month and all time)
/inventory – supplier stock and prices
/expense 250 ads Instagram boost – record money you spent
   (categories: ads, rto, software, samples, domain, other)
/shipping – where every order is (supplier, courier, tracking)
/track 1023 Delhivery 1234567890 – enter tracking by hand (only if automatic tracking fails)
/pending – approvals waiting for you
/help – this list

Buttons only record your decision. No button can ever pay, refund or spend money."""


class Bot:
    def __init__(self, cfg, db, tg, jobs):
        self.cfg, self.db, self.tg, self.jobs = cfg, db, tg, jobs

    def handle_update(self, u):
        if "callback_query" in u:
            cb = u["callback_query"]
            if not self._is_owner(cb.get("from", {}), cb.get("message", {}).get("chat", {})):
                return self._intruder(cb.get("from", {}))
            return self._callback(cb)
        msg = u.get("message")
        if not msg or "text" not in msg:
            return
        if not self._is_owner(msg.get("from", {}), msg.get("chat", {})):
            return self._intruder(msg.get("from", {}))
        return self.command(msg["text"].strip())

    def _is_owner(self, user, chat):
        return (self.cfg.tg_owner_id and user.get("id") == self.cfg.tg_owner_id
                and chat.get("type", "private") == "private")

    def _intruder(self, user):
        day = time.strftime("%Y-%m-%d")
        self.jobs.n.event(f"intruder-{user.get('id')}-{day}", "warning", "Someone else tried to use your bot",
                          f"Telegram user id {user.get('id')} (@{user.get('username', '?')}) was ignored.",
                          kind="security")

    def _callback(self, cb):
        data = cb.get("data", "")
        try:
            _, aid, choice = data.split(":")
            result = self.jobs.decide(int(aid), choice == "yes")
        except ValueError:
            result = "Unknown button."
        self.tg.answer_callback(cb["id"], result)
        mid = cb.get("message", {}).get("message_id")
        if mid:
            self.tg.clear_buttons(mid, result)
        return result

    def command(self, text):
        parts = text.split()
        cmd = parts[0].split("@")[0].lower()
        fn = {"/start": self.c_help, "/help": self.c_help, "/status": self.c_status,
              "/orders": self.c_orders, "/alerts": self.c_alerts, "/profit": self.c_profit,
              "/inventory": self.c_inventory, "/expense": self.c_expense, "/track": self.c_track,
              "/pending": self.c_pending, "/shipping": self.c_shipping}.get(cmd)
        reply = fn(parts[1:]) if fn else "I don't know that command. Send /help."
        self.tg.send(reply)
        return reply

    def c_help(self, _):
        return HELP

    def c_status(self, _):
        checks = self.jobs.health()
        last = float(self.db.get("last_job_ts", 0) or 0)
        ago = f"{(time.time() - last) / 60:.0f} min ago" if last else "never"
        lines = [f"{'✅' if ok else '❌'} {esc(k)}" for k, ok in checks.items()]
        return "<b>System status</b>\n" + "\n".join(lines) + f"\nLast automation run: {ago}"

    def c_orders(self, _):
        rows = self.db.q("SELECT * FROM orders ORDER BY created DESC LIMIT 10")
        if not rows:
            return "No orders yet."
        out = ["<b>Last 10 orders</b>"]
        for r in rows:
            out.append(f"#{r['number']} ₹{r['total']:.0f} {r['status']} · {r['fulfil_state']}"
                       + (f" · {esc(r['tracking'])}" if r["tracking"] else ""))
        return "\n".join(out)

    def c_alerts(self, _):
        rows = self.db.q("SELECT * FROM events WHERE severity IN ('warning','critical') "
                         "ORDER BY created DESC LIMIT 10")
        if not rows:
            return "No problems recorded. 👍"
        return "<b>Recent alerts</b>\n" + "\n".join(
            f"{time.strftime('%d %b %H:%M', time.gmtime(r['created'] + self.cfg.tz_offset_min * 60))} "
            f"{'🚨' if r['severity'] == 'critical' else '⚠️'} {esc(r['title'])}" for r in rows)

    def c_profit(self, _):
        from .jobs import now_local
        import datetime as dt
        n = now_local(self.cfg)
        month_start = dt.datetime(n.year, n.month, 1, tzinfo=dt.timezone.utc).timestamp() \
            - self.cfg.tz_offset_min * 60
        out = []
        for label, since in (("This month", month_start), ("All time", 0)):
            f = self.jobs.finance(since)
            exp = ", ".join(f"{k} ₹{v:.0f}" for k, v in f["expenses"].items()) or "none"
            out.append(f"<b>{label}</b> ({f['orders']} orders)\n"
                       f"Revenue (money customers paid): ₹{f['revenue']:.0f}\n"
                       f"Refunds: ₹{f['refunds']:.0f}\n"
                       f"Product + supplier shipping (est.): ₹{f['product_and_shipping_cost']:.0f}\n"
                       + (f"GST inside sales (est.): ₹{f['gst_in_sales_est']:.0f}\n" if f["gst_in_sales_est"] else "")
                       + f"= Gross margin: ₹{f['gross_margin']:.0f}\n"
                       f"Payment fees (est.): ₹{f['gateway_fees_est']:.0f}\n"
                       f"Expenses: {exp}\n"
                       f"= <b>Net profit: ₹{f['net_profit']:.0f}</b>")
        allf = self.jobs.finance(0)
        out.append(f"Cash available (estimate): ₹{self.cfg.starting_capital + allf['net_profit']:.0f} "
                   f"(starting ₹{self.cfg.starting_capital:.0f} + net profit)")
        return "\n\n".join(out)

    STATE_TEXT = {"new": "new", "review": "waiting for your approval", "payment-wait": "checking payment",
                  "payment-failed": "PAYMENT NOT VERIFIED", "submitting": "sending to supplier",
                  "retry": "supplier retry pending", "waiting-supplier": "supplier not connected",
                  "failed": "SUPPLIER ORDER FAILED", "submitted": "at Qikink, printing",
                  "shipped": "shipped", "delivered": "delivered", "rto": "RETURNING (RTO)",
                  "cancelled": "cancelled", "refund-pending": "refund pending"}

    def c_shipping(self, _):
        rows = self.db.q("SELECT * FROM orders ORDER BY created DESC LIMIT 15")
        if not rows:
            return "No orders yet."
        counts = {}
        for r in self.db.q("SELECT fulfil_state, COUNT(*) c FROM orders GROUP BY fulfil_state"):
            counts[r["fulfil_state"]] = r["c"]
        out = ["<b>Shipping</b> · " + ", ".join(f"{self.STATE_TEXT.get(k, k)}: {v}" for k, v in counts.items())]
        for r in rows:
            out.append(f"#{r['number']}: {esc(self.STATE_TEXT.get(r['fulfil_state'], r['fulfil_state']))}"
                       + (f" · Qikink {esc(r['supplier_ref'])}" if r["supplier_ref"] else "")
                       + (f" · {esc(r['tracking'])}" if r["tracking"] else "")
                       + (f"\n   ⚠️ {esc(r['last_error'][:120])}" if r["last_error"] else ""))
        return "\n".join(out)

    def c_inventory(self, _):
        if not self.jobs.products:
            return "No products linked yet."
        out = ["<b>Products</b>"]
        for p in self.jobs.products:
            if str(p.get("supplier", "deodap")).lower() != "deodap":
                out.append(f"• {esc(p['name'])}: print-on-demand (always available), supplier ₹"
                           f"{p['supplier_cost_inr']}, you sell ₹{p.get('sell_price_inr', '?')}"
                           + ("" if p.get("woo_product_id") else " · not linked to the store yet"))
                continue
            h = p["supplier_handle"]
            av = self.db.get(f"avail:{h}")
            price = self.db.get(f"price:{h}")
            state = "unknown (not checked yet)" if av is None else ("in stock" if av == "1" else "OUT OF STOCK")
            out.append(f"• {esc(p['name'])}: {state}" + (f", supplier ₹{float(price):.0f}" if price else "")
                       + f", you sell ₹{p.get('sell_price_inr', '?')}")
        return "\n".join(out)

    def c_expense(self, args):
        cats = ("ads", "rto", "software", "samples", "domain", "other")
        try:
            amount = float(args[0])
            assert 0 < amount < 1_000_000
        except Exception:
            return "Usage: /expense 250 ads Instagram boost"
        cat = args[1].lower() if len(args) > 1 and args[1].lower() in cats else "other"
        note = " ".join(args[2:] if len(args) > 1 and args[1].lower() in cats else args[1:])
        self.db.x("INSERT INTO expenses(ts,amount,category,note) VALUES(?,?,?,?)",
                  (time.time(), amount, cat, note))
        return f"Recorded ₹{amount:.0f} under {cat}."

    def c_track(self, args):
        if len(args) < 3:
            return "Usage: /track 1023 Delhivery 1234567890"
        return self.jobs.track(args[0], args[1], args[2])

    def c_pending(self, _):
        rows = self.db.q("SELECT * FROM approvals WHERE status='pending' ORDER BY created")
        if not rows:
            return "Nothing waiting for you. ✅"
        for r in rows[:5]:  # re-send with buttons
            self.tg.send(f"🟡 <b>{esc(r['title'])}</b>\n{esc(r['body'])}",
                         buttons=[[("✅ Approve", f"a:{r['id']}:yes"), ("❌ Reject", f"a:{r['id']}:no")]])
        return f"{len(rows)} item(s) waiting (showing up to 5 above)."

    def poll_forever(self, stop):
        offset = int(self.db.get("tg_offset", 0))
        while not stop.is_set():
            try:
                for u in self.tg.updates(offset):
                    offset = u["update_id"] + 1
                    self.db.set("tg_offset", offset)  # saved first: an update is never handled twice
                    try:
                        self.handle_update(u)
                    except Exception:
                        log.exception("update failed: %s", json.dumps(u)[:300])
            except Exception:
                log.exception("telegram polling error")
                stop.wait(10)
