"""Routine jobs. n8n calls these on a schedule through the internal API."""
import datetime as dt
import json
import logging
import os
import shutil
import time

from . import http, supplier
from .notify import esc

log = logging.getLogger("jobs")
PAID = ("processing", "completed")


def now_local(cfg):
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(minutes=cfg.tz_offset_min)


class Jobs:
    def __init__(self, cfg, db, notifier, woo, products=None):
        self.cfg, self.db, self.n, self.woo = cfg, db, notifier, woo
        self.products = products if products is not None else supplier.load_products(cfg.products_file)
        self.by_woo_id = {int(p["woo_product_id"]): p for p in self.products if p.get("woo_product_id")}

    def touch(self):
        """Every job call proves the scheduler (n8n) is alive."""
        self.db.set("last_job_ts", time.time())
        if self.db.get("scheduler_down") == "1":
            self.db.set("scheduler_down", "0")
            self.n.event(f"scheduler-up-{int(time.time())}", "info", "Automation scheduler is running again")

    # ---------------------------------------------------------------- orders
    def sync_orders(self):
        if not self.woo.enabled:
            return {"skipped": "WooCommerce keys not set"}
        cursor = self.db.get("orders_cursor", "2020-01-01T00:00:00")
        try:
            orders = self.woo.orders_modified_since(cursor)
        except Exception as e:
            self.n.event(f"woo-api-fail-{int(time.time() // 3600)}", "critical",
                         "Cannot read orders from the store", str(e)[:300], kind="failure")
            return {"error": str(e)[:200]}
        for o in orders:
            self.process_order(o)
            cursor = max(cursor, o.get("date_modified_gmt") or cursor)
        self.db.set("orders_cursor", cursor)
        return {"synced": len(orders)}

    def _cost(self, items):
        cost, unknown = 0.0, []
        for it in items:
            p = self.by_woo_id.get(int(it.get("product_id") or 0))
            if p:
                cost += float(p["supplier_cost_inr"]) * int(it["quantity"])
            else:
                unknown.append(it["name"])
        return cost + (self.cfg.supplier_ship_inr if items else 0), unknown

    def process_order(self, o):
        oid = int(o["id"])
        prev = self.db.q("SELECT status, fulfil_state FROM orders WHERE woo_id=?", (oid,))
        prev_status = prev[0]["status"] if prev else None
        fulfil = prev[0]["fulfil_state"] if prev else "new"
        items = [{"name": li["name"], "quantity": li["quantity"], "product_id": li.get("product_id"),
                  "total": li.get("total")} for li in o.get("line_items", [])]
        cost, unknown = self._cost(items)
        refunded = sum(-float(r.get("total") or 0) for r in o.get("refunds", []))
        s = o.get("shipping") or {}
        b = o.get("billing") or {}
        customer = {"name": f"{s.get('first_name') or b.get('first_name','')} {s.get('last_name') or b.get('last_name','')}".strip(),
                    "address": ", ".join(x for x in [s.get("address_1"), s.get("address_2"), s.get("city"),
                                                      s.get("state"), s.get("postcode")] if x),
                    "phone": s.get("phone") or b.get("phone", "")}
        self.db.x("""INSERT INTO orders(woo_id,number,status,total,shipping_total,payment_method,
                     transaction_id,created,modified,customer,items,refunded,cost_estimate)
                     VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
                     ON CONFLICT(woo_id) DO UPDATE SET status=excluded.status,total=excluded.total,
                     shipping_total=excluded.shipping_total,transaction_id=excluded.transaction_id,
                     modified=excluded.modified,customer=excluded.customer,items=excluded.items,
                     refunded=excluded.refunded,cost_estimate=excluded.cost_estimate""",
                  (oid, str(o.get("number", oid)), o["status"], float(o.get("total") or 0),
                   float(o.get("shipping_total") or 0), o.get("payment_method", ""),
                   o.get("transaction_id", ""), o.get("date_created_gmt", ""),
                   o.get("date_modified_gmt", ""), json.dumps(customer), json.dumps(items),
                   refunded, cost))
        num = o.get("number", oid)
        status = o["status"]
        if status == prev_status:
            return
        if unknown:
            self.n.event(f"unmapped-{oid}", "warning", f"Order #{num}: product not linked to a supplier",
                         "Add it to config/products.json: " + ", ".join(unknown))
        if status == "processing":
            if o.get("payment_method") == "cod":
                self.n.approval(f"cod-{oid}", "cod", oid, f"COD order #{num} (₹{o['total']})",
                                f"Cash on delivery: you must pay the supplier first (about ₹{cost:.0f}) "
                                f"and risk a return.\nShip to: {customer['address']}\n"
                                "Approve = keep the order. Reject = cancel it.",
                                approve="✅ Keep order", reject="❌ Cancel order")
            elif not o.get("transaction_id"):
                self.n.event(f"payment-unverified-{oid}", "critical", f"Order #{num}: payment not verified",
                             "Marked paid but has no payment reference. Do NOT ship until checked in Razorpay.",
                             kind="payment")
            else:
                self.request_fulfilment(oid)
        elif status == "cancelled" and fulfil == "placed":
            self.n.approval(f"cancel-{oid}", "cancel", oid, f"Order #{num} cancelled after supplier order",
                            "Approve = I will cancel it on DeoDap and refund the customer myself. "
                            "The bot does not move money.", approve="✅ Will handle", reject="Later")
        elif status in ("refunded", "failed", "cancelled"):
            self.n.event(f"order-{oid}-{status}", "routine", f"Order #{num} {status}")
        elif status == "on-hold":
            self.n.event(f"order-{oid}-onhold", "warning", f"Order #{num} is on hold",
                         "Usually an unconfirmed payment. Check it in WooCommerce → Orders.")

    def request_fulfilment(self, oid):
        r = self.db.q("SELECT * FROM orders WHERE woo_id=?", (oid,))[0]
        items, cust = json.loads(r["items"]), json.loads(r["customer"])
        lines = []
        for it in items:
            p = self.by_woo_id.get(int(it.get("product_id") or 0))
            link = p["supplier_url"] if p else "(not linked)"
            lines.append(f"• {it['quantity']} × {it['name']}\n  {link}")
        body = (f"Customer paid ₹{r['total']:.0f} (ref {r['transaction_id']}).\n"
                + "\n".join(lines)
                + f"\nShip to: {cust['name']}, {cust['address']}, ph {cust['phone']}\n"
                f"Estimated supplier cost incl. shipping: ₹{r['cost_estimate']:.0f}\n"
                "Place this order on DeoDap with the customer's address, then tap ‘Placed’.")
        self.n.approval(f"fulfil-{oid}", "fulfil", oid, f"Ship order #{r['number']}", body,
                        approve="✅ Placed on DeoDap", reject="⚠️ Can't fulfil")

    # ------------------------------------------------------------- decisions
    def decide(self, aid, yes):
        rows = self.db.q("SELECT * FROM approvals WHERE id=?", (aid,))
        if not rows:
            return "Unknown request."
        a = rows[0]
        if a["status"] != "pending":
            return f"Already {a['status']}."  # double taps do nothing
        self.db.x("UPDATE approvals SET status=?, decided=? WHERE id=?",
                  ("approved" if yes else "rejected", time.time(), aid))
        kind, ref = a["kind"], a["ref"]
        try:
            if kind == "fulfil":
                oid = int(ref)
                if yes:
                    self.db.x("UPDATE orders SET fulfil_state='placed' WHERE woo_id=?", (oid,))
                    self._woo_safe(lambda: self.woo.add_note(oid, "Placed with supplier (owner confirmed)."))
                    return "Marked as placed. Send /track <order no> <courier> <AWB> when you get tracking."
                self.db.x("UPDATE orders SET fulfil_state='problem' WHERE woo_id=?", (oid,))
                self.n.approval(f"refund-{oid}", "refund", oid, f"Refund order {ref}?",
                                "You marked this order as unfulfillable. Approve = I will refund it in "
                                "WooCommerce → Orders → Refund. The bot never refunds by itself.",
                                approve="✅ I'll refund", reject="Keep trying")
                return "Marked as a problem. A refund decision has been sent."
            if kind == "cod":
                oid = int(ref)
                if yes:
                    self.request_fulfilment(oid)
                    return "COD order kept. Shipping request sent."
                self._woo_safe(lambda: self.woo.set_status(oid, "cancelled"))
                return "COD order cancelled in the store."
            if kind == "price" and not yes:
                self._woo_safe(lambda: self.woo.set_stock(int(ref), False))
                return "Product paused (shown as out of stock)."
            if kind == "refund" and yes:
                self.db.x("UPDATE orders SET fulfil_state='refund-pending' WHERE woo_id=?", (int(ref),))
        except Exception as e:
            log.exception("decision follow-up failed")
            return f"Recorded, but the follow-up failed: {e}"
        return "Recorded."

    def _woo_safe(self, fn):
        if self.woo.enabled:
            fn()

    def track(self, number, courier, awb):
        r = self.db.q("SELECT woo_id FROM orders WHERE number=?", (str(number),))
        if not r:
            return "No order with that number."
        oid = r[0]["woo_id"]
        self.db.x("UPDATE orders SET tracking=?, fulfil_state='shipped' WHERE woo_id=?",
                  (f"{courier} {awb}", oid))
        self._woo_safe(lambda: self.woo.add_note(
            oid, f"Your order has shipped with {courier}. Tracking number: {awb}. "
                 "Delivery usually takes 4–8 working days.", customer=True))
        self._woo_safe(lambda: self.woo.set_status(oid, "completed"))
        return (f"Order #{number}: tracking saved, order completed and a shipping email sent to the customer"
                + ("." if os.environ.get("SMTP_USER") else " — BUT email is not set up yet, so it will not arrive."))

    # -------------------------------------------------------------- inventory
    def inventory(self):
        report = []
        for p in self.products:
            h = p["supplier_handle"]
            try:
                st = supplier.deodap_status(h)
            except Exception as e:
                self.n.event(f"supplier-fail-{h}-{int(time.time() // 21600)}", "warning",
                             "Supplier check failed", f"{h}: {str(e)[:150]}", kind="supplier")
                continue
            prev = self.db.get(f"avail:{h}", "1")
            self.db.set(f"avail:{h}", "1" if st["available"] else "0")
            self.db.set(f"price:{h}", st["price"])
            pid = p.get("woo_product_id")
            if not st["available"] and prev == "1":
                if pid:
                    self._woo_safe(lambda: self.woo.set_stock(int(pid), False))
                self.n.event(f"oos-{h}-{int(time.time())}", "warning", f"{p['name']} is out of stock at supplier",
                             "I hid it from sale automatically (out of stock).", kind="supplier")
            elif st["available"] and prev == "0":
                if pid:
                    self._woo_safe(lambda: self.woo.set_stock(int(pid), True))
                self.n.event(f"back-{h}-{int(time.time())}", "routine", f"{p['name']} back in stock")
            base = float(p["supplier_cost_inr"])
            if base and abs(st["price"] - base) / base * 100 >= self.cfg.price_alert_pct:
                sell = float(p.get("sell_price_inr") or 0)
                margin = sell - st["price"] - self.cfg.supplier_ship_inr - sell * self.cfg.gateway_fee_pct / 100
                self.n.approval(f"price-{h}-{st['price']}", "price", pid or 0,
                                f"Supplier price changed: {p['name']}",
                                f"Was ₹{base:.0f}, now ₹{st['price']:.0f}. At your price ₹{sell:.0f} "
                                f"you'd make about ₹{margin:.0f} per order before ads.\n"
                                "Approve = keep selling. Reject = pause the product. "
                                "(Update supplier_cost_inr in products.json afterwards.)",
                                approve="✅ Keep selling", reject="⏸ Pause product")
            report.append({"handle": h, **st})
        return {"checked": len(report), "items": report}

    # ----------------------------------------------------------------- health
    def health(self):
        checks = {}
        store = self.cfg.store_public_url or self.cfg.woo_url
        checks["Website"] = http.status_of(store) == 200
        checks["Automation (n8n)"] = http.status_of(self.cfg.n8n_health_url) == 200
        if self.woo.enabled:
            try:
                self.woo._call("GET", "orders", {"per_page": 1})
                checks["Store order API"] = True
            except Exception:
                checks["Store order API"] = False
            if self.db.get("expect_gateway"):
                try:
                    g = self.woo._call("GET", f"payment_gateways/{self.db.get('expect_gateway')}")
                    checks["Payment gateway"] = bool(g.get("enabled"))
                except Exception:
                    checks["Payment gateway"] = False
        if os.path.isdir(self.cfg.backup_dir):
            files = [os.path.join(self.cfg.backup_dir, f) for f in os.listdir(self.cfg.backup_dir)]
            newest = max((os.path.getmtime(f) for f in files), default=0)
            checks["Backups"] = time.time() - newest < self.cfg.backup_max_age_h * 3600
        checks["Customer emails (SMTP)"] = bool(os.environ.get("SMTP_HOST") and os.environ.get("SMTP_USER"))
        du = shutil.disk_usage("/data" if os.path.isdir("/data") else "/")
        checks["Disk space"] = du.free / du.total > 0.10
        for name, ok in checks.items():
            self._transition(name, ok)
        return checks

    def _transition(self, name, ok):
        k = f"health:{name}"
        fails = int(self.db.get(k + ":fails", "0"))
        was_down = self.db.get(k + ":down") == "1"
        if ok:
            self.db.set(k + ":fails", 0)
            if was_down:
                self.db.set(k + ":down", 0)
                self.n.event(f"{k}:up:{int(time.time())}", "info", f"{name} recovered")
            return
        fails += 1
        self.db.set(k + ":fails", fails)
        if fails >= 2 and not was_down:  # two failures in a row = real problem, not a blip
            self.db.set(k + ":down", 1)
            sev = "warning" if name in ("Disk space", "Backups") else "critical"
            self.n.event(f"{k}:down:{int(time.time())}", sev, f"{name} problem",
                         "Detected by the health check. See docs/RUNBOOK.md for the fix.", kind="failure")

    def watchdog(self):
        last = float(self.db.get("last_job_ts", time.time()))
        if time.time() - last > self.cfg.scheduler_silence_min * 60 and self.db.get("scheduler_down") != "1":
            self.db.set("scheduler_down", "1")
            self.n.event(f"scheduler-down-{int(time.time())}", "critical", "Automation scheduler stopped",
                         "n8n has not run any job for a while. Orders are not being checked.", kind="failure")

    # ---------------------------------------------------------------- reports
    def finance(self, since_ts=0):
        rows = self.db.q("SELECT * FROM orders")
        rev = refunds = cost = prepaid = 0.0
        n = 0
        for r in rows:
            created = _ts(r["created"])
            if created < since_ts:
                continue
            if r["status"] in PAID or (r["status"] == "refunded"):
                n += 1
                rev += r["total"]
                refunds += r["refunded"]
                if r["status"] in PAID:
                    cost += r["cost_estimate"]
                if r["payment_method"] != "cod":
                    prepaid += r["total"]
        exp = {}
        for e in self.db.q("SELECT category, SUM(amount) s FROM expenses WHERE ts>=? GROUP BY category",
                           (since_ts,)):
            exp[e["category"]] = e["s"]
        fees = prepaid * self.cfg.gateway_fee_pct / 100
        gross = rev - refunds - cost
        net = gross - fees - sum(exp.values())
        return {"orders": n, "revenue": rev, "refunds": refunds, "product_and_shipping_cost": cost,
                "gross_margin": gross, "gateway_fees_est": fees, "expenses": exp, "net_profit": net}

    def daily_report(self):
        today = now_local(self.cfg).date()
        start = dt.datetime(today.year, today.month, today.day, tzinfo=dt.timezone.utc).timestamp() - self.cfg.tz_offset_min * 60
        f = self.finance(start)
        pending = self.db.q("SELECT COUNT(*) c FROM approvals WHERE status='pending'")[0]["c"]
        unshipped = self.db.q("SELECT COUNT(*) c FROM orders WHERE status='processing' "
                              "AND fulfil_state IN ('new','placed')")[0]["c"]
        body = (f"Orders today: {f['orders']}\nRevenue: ₹{f['revenue']:.0f}\n"
                f"Gross margin (after product+shipping, refunds): ₹{f['gross_margin']:.0f}\n"
                f"Net profit today (after fees, ads, expenses): ₹{f['net_profit']:.0f}\n"
                f"Waiting for you: {pending} approval(s); orders not yet shipped: {unshipped}")
        self.n.event(f"report-{today}", "info", f"Daily report {today}", body, kind="report")
        return f

    def content_ideas(self):
        """Weekly draft ideas. Drafts only: nothing is ever published automatically."""
        names = [p["name"] for p in self.products] or ["your products"]
        hooks = ["POV: you stopped wasting 10 minutes on {p}", "3 ways {p} saves you time every morning",
                 "Is {p} worth it? Honest 15-second test", "The ₹{price} kitchen upgrade nobody talks about",
                 "Hostel / PG kitchen hack: {p}"]
        ideas = []
        for i, p in enumerate(self.products or [{"name": names[0], "sell_price_inr": ""}]):
            ideas.append(hooks[i % len(hooks)].format(p=p["name"], price=p.get("sell_price_inr", "")))
        if self.cfg.ollama_url:
            try:
                _, r = http.request("POST", f"{self.cfg.ollama_url}/api/generate", body={
                    "model": "llama3.2:3b", "stream": False,
                    "prompt": "Write 5 short Instagram Reel hooks (max 12 words each) for an Indian "
                              f"kitchen-gadget brand selling: {', '.join(names)}. No fake claims."}, timeout=120)
                ideas.append(r.get("response", "").strip())
            except Exception:
                log.exception("ollama failed")
        week = now_local(self.cfg).strftime("%G-W%V")
        self.n.event(f"content-{week}", "info", "This week's content drafts (not published)",
                     "\n".join(f"• {i}" for i in ideas), kind="marketing")
        return {"ideas": ideas}


def _ts(iso):
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "")).replace(tzinfo=dt.timezone.utc).timestamp()
    except Exception:
        return 0
