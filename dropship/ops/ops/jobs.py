"""Routine jobs. n8n calls these on a schedule through the internal API."""
import datetime as dt
import json
import logging
import os
import shutil
import time

from . import http, qikink, risk, supplier

log = logging.getLogger("jobs")
PAID = ("processing", "completed")


def now_local(cfg):
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(minutes=cfg.tz_offset_min)


class Jobs:
    def __init__(self, cfg, db, notifier, woo, products=None):
        self.cfg, self.db, self.n, self.woo = cfg, db, notifier, woo
        self.products = products if products is not None else supplier.load_products(cfg.products_file)
        self.by_woo_id = {int(p["woo_product_id"]): p for p in self.products if p.get("woo_product_id")}
        self.qk = qikink.Qikink(cfg)
        self.rzp = risk.Razorpay(cfg)

    def touch(self):
        """Every job call proves the scheduler (n8n) is alive."""
        self.db.set("last_job_ts", time.time())
        if self.db.get("scheduler_down") == "1":
            self.db.set("scheduler_down", "0")
            self.n.event(f"scheduler-up-{int(time.time())}", "info", "Automation scheduler is running again")

    # ---------------------------------------------------------------- orders
    # fulfil_state: new -> (review | payment-wait) -> submitting -> submitted -> shipped -> delivered
    #               side states: retry, waiting-supplier, failed, payment-failed, rto, cancelled, refund-pending
    SENT = ("submitting", "submitted", "shipped", "delivered", "rto")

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
        return {"synced": len(orders), "retried": self.retry_pending()}

    def _cost(self, items, cod=False):
        cost, ship, unknown = 0.0, 0.0, []
        for it in items:
            p = self.by_woo_id.get(int(it.get("product_id") or 0))
            if p and _skus(p):
                cost += float(p["supplier_cost_inr"]) * int(it["quantity"])
                # per-product shipping (Qikink charges per 500 g); summing is conservative
                ship += float(p.get("ship_inr") or self.cfg.supplier_ship_inr) * int(it["quantity"])
            else:
                unknown.append(it["name"])
        if items:
            cost += max(ship, self.cfg.supplier_ship_inr) + (self.cfg.cod_fee_inr if cod else 0)
        return cost, unknown

    def process_order(self, o):
        oid = int(o["id"])
        prev = self.db.q("SELECT status, fulfil_state FROM orders WHERE woo_id=?", (oid,))
        prev_status = prev[0]["status"] if prev else None
        fulfil = prev[0]["fulfil_state"] if prev else "new"
        items = [{"name": li["name"], "quantity": li["quantity"], "product_id": li.get("product_id"),
                  "total": li.get("total")} for li in o.get("line_items", [])]
        cod = o.get("payment_method") == "cod"
        cost, unknown = self._cost(items, cod)
        refunded = sum(-float(r.get("total") or 0) for r in o.get("refunds", []))
        s = dict(o.get("shipping") or {})
        b = o.get("billing") or {}
        for k in ("first_name", "last_name", "address_1", "address_2", "city", "state", "postcode", "phone"):
            s[k] = s.get(k) or b.get(k, "")  # WooCommerce often keeps phone only in billing
        s["email"] = b.get("email", "")
        s["country"] = s.get("country") or b.get("country") or "IN"
        s["name"] = f"{s['first_name']} {s['last_name']}".strip()
        s["address"] = ", ".join(x for x in [s["address_1"], s["address_2"], s["city"], s["state"], s["postcode"]] if x)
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
                   o.get("date_modified_gmt", ""), json.dumps(s), json.dumps(items), refunded, cost))
        num = o.get("number", oid)
        status = o["status"]
        if status == prev_status:
            return
        if status == "processing":
            if fulfil in self.SENT:
                return
            if cod:
                flags = risk.order_flags(o, s, self._same_phone(oid, s), self.cfg) + self._link_flags(unknown)
                self._set(oid, fulfil_state="review", flags=json.dumps(flags))
                self.n.approval(f"cod-{oid}", "cod", oid, f"COD order #{num} (₹{o['total']}) — confirm first",
                                "Cash on delivery: the supplier charges you about "
                                f"₹{cost:.0f} now and a refused parcel costs you return shipping.\n"
                                f"Ship to: {s['name']}, {s['address']}, ph {s['phone']}\n"
                                + (("⚠️ " + "; ".join(flags) + "\n") if flags else "Address checks passed.\n")
                                + "Call or WhatsApp the customer to confirm, then:\n"
                                "Approve = send to supplier. Reject = cancel the order.",
                                approve="✅ Confirmed, send", reject="❌ Cancel order")
            elif not o.get("transaction_id"):
                self._set(oid, fulfil_state="payment-failed")
                self.n.event(f"payment-unverified-{oid}", "critical", f"Order #{num}: payment not verified",
                             "Marked paid but has no payment reference. It was NOT sent to the supplier. "
                             "Check it in Razorpay.", kind="payment")
            else:
                self.verify_and_fulfil(oid)
        elif status in ("cancelled", "refunded") and fulfil in self.SENT:
            self.n.approval(f"cancel-{oid}", "cancel", oid, f"Order #{num} {status} after it went to Qikink",
                            "Cancel it in the Qikink dashboard (Orders) if it has not shipped yet. "
                            "Approve once done. The bot does not move money.",
                            approve="✅ Done", reject="Later")
        elif status == "refunded":
            self._set(oid, fulfil_state="cancelled")
            self.n.event(f"order-{oid}-refunded", "info", f"Order #{num} refunded",
                         f"₹{refunded:.0f} refunded in WooCommerce.", kind="refund")
        elif status in ("failed", "cancelled"):
            if fulfil not in self.SENT:
                self._set(oid, fulfil_state="cancelled")
            self.n.event(f"order-{oid}-{status}", "routine", f"Order #{num} {status}")
        elif status == "on-hold":
            self.n.event(f"order-{oid}-onhold", "warning", f"Order #{num} is on hold",
                         "Usually an unconfirmed payment. Check it in WooCommerce → Orders.", kind="payment")

    def _set(self, oid, **kv):
        cols = ", ".join(f"{k}=?" for k in kv)
        self.db.x(f"UPDATE orders SET {cols} WHERE woo_id=?", (*kv.values(), oid))

    def _row(self, oid):
        return self.db.q("SELECT * FROM orders WHERE woo_id=?", (oid,))[0]

    def _same_phone(self, oid, s):
        ph = risk.phone10(s.get("phone"))
        if not ph:
            return 0
        since = time.time() - 86400
        n = 0
        for r in self.db.q("SELECT customer, created, status FROM orders WHERE woo_id<>?", (oid,)):
            if r["status"] in ("processing", "completed", "on-hold") and _ts(r["created"]) >= since \
                    and risk.phone10(json.loads(r["customer"] or "{}").get("phone")) == ph:
                n += 1
        return n

    def _link_flags(self, unknown):
        return [f"product not linked to a Qikink product: {', '.join(unknown)}"] if unknown else []

    def _spent_today(self):
        start = time.time() - 86400
        r = self.db.q("SELECT COALESCE(SUM(cost_estimate),0) s FROM orders WHERE submitted_ts>=?", (start,))
        return r[0]["s"]

    def verify_and_fulfil(self, oid):
        """Prepaid order: verify payment, run risk checks, then send to the supplier automatically."""
        r = self._row(oid)
        if r["fulfil_state"] in self.SENT:
            return
        if self.rzp.enabled:
            ok, why = self.rzp.verify(r["transaction_id"], r["total"])
            if ok is None:
                self._set(oid, fulfil_state="payment-wait", last_error=why)
                return
            if not ok:
                self._set(oid, fulfil_state="payment-failed", last_error=why)
                self.n.event(f"payment-mismatch-{oid}", "critical", f"Order #{r['number']}: payment check failed",
                             f"{why}. NOT sent to the supplier. Check Razorpay → Payments.", kind="payment")
                return
        s = json.loads(r["customer"])
        items = json.loads(r["items"])
        o = {"total": r["total"], "line_items": items, "billing": {"email": s.get("email", "")}}
        _, unknown = self._cost(items)
        flags = risk.order_flags(o, s, self._same_phone(oid, s), self.cfg) + self._link_flags(unknown)
        if self._spent_today() + r["cost_estimate"] > self.cfg.daily_supplier_limit_inr:
            flags.append(f"daily supplier spend limit ₹{self.cfg.daily_supplier_limit_inr:.0f} would be passed")
        if flags or not self.cfg.auto_fulfil:
            self._set(oid, fulfil_state="review", flags=json.dumps(flags))
            self.n.approval(f"risk-{oid}", "risk", oid, f"Order #{r['number']} needs a look before shipping",
                            f"Paid ₹{r['total']:.0f} (ref {r['transaction_id']}).\n"
                            f"Ship to: {s['name']}, {s['address']}, ph {s['phone']}\n"
                            + ("⚠️ " + "; ".join(flags) if flags else "Auto-send is switched off.")
                            + "\nApprove = send to supplier. Reject = cancel (you then refund in WooCommerce).",
                            approve="✅ Send to supplier", reject="❌ Cancel order")
            return
        self.submit(oid)

    def _payload(self, r):
        s, items = json.loads(r["customer"]), json.loads(r["items"])
        lines = []
        for it in items:
            p = self.by_woo_id[int(it["product_id"])]
            qty = int(it["quantity"])
            parts = _skus(p)  # a set (e.g. couple mugs) is several Qikink products
            unit = float(it.get("total") or 0) / max(qty, 1) / len(parts)
            for sku, extra in parts:
                line = {"search_from_my_products": 1, "sku": sku, "quantity": str(qty), "price": str(round(unit))}
                line.update(extra)  # sandbox design fields, if any
                lines.append(line)
        return {"order_number": qikink.order_number(r["number"]), "qikink_shipping": "1",
                "gateway": "COD" if r["payment_method"] == "cod" else "Prepaid",
                "total_order_value": str(round(r["total"])), "line_items": lines,
                "shipping_address": {"first_name": s["first_name"], "last_name": s.get("last_name") or ".",
                                     "address1": s["address_1"], "address2": s.get("address_2", ""),
                                     "phone": risk.phone10(s["phone"]), "email": s.get("email", ""),
                                     "city": s["city"], "zip": s["postcode"], "province": s["state"],
                                     "country_code": "IN"}}

    def submit(self, oid):
        """Send one order to Qikink exactly once. Safe to call again after any crash."""
        r = self._row(oid)
        if r["fulfil_state"] in ("submitted", "shipped", "delivered", "rto"):
            return "already sent"
        if not self.qk.enabled:
            self._set(oid, fulfil_state="waiting-supplier")
            self.n.event("qikink-not-connected", "critical", "Supplier not connected: orders are waiting",
                         "Add QIKINK_CLIENT_ID and QIKINK_CLIENT_SECRET to infra/.env on the server "
                         "(docs/STEP-BY-STEP.md). Waiting orders are sent automatically afterwards.", kind="supplier")
            return "waiting for supplier keys"
        attempts = (r["attempts"] or 0) + 1
        self._set(oid, fulfil_state="submitting", attempts=attempts)
        number = qikink.order_number(r["number"])
        try:
            existing = self.qk.find_order(number)  # idempotency: never create twice
            if existing:
                ref = qikink.ref_of(existing, number)
            else:
                ref = qikink.ref_of(self.qk.create_order(self._payload(r)), number)
        except qikink.QikinkError as e:
            err = str(e)[:300]
            if e.wallet:
                self._set(oid, fulfil_state="retry", last_error=err)
                self.n.event(f"qikink-wallet-{int(time.time() // 3600)}", "critical",
                             "Qikink wallet needs a top-up",
                             f"Order #{r['number']} is waiting. Top up the Qikink wallet yourself "
                             "(Qikink dashboard → Wallet); I retry every 5 minutes. I never pay for you.",
                             kind="supplier")
                return "wallet"
            if e.retryable and attempts < self.cfg.fulfil_max_attempts:
                self._set(oid, fulfil_state="retry", last_error=err)
                return "will retry"
            self._set(oid, fulfil_state="failed", last_error=err)
            self.n.approval(f"retry-{oid}-{attempts}", "retry", oid, f"Order #{r['number']}: supplier order failed",
                            f"After {attempts} attempt(s): {err}\n"
                            "Approve = try again now. Reject = give up (you then refund in WooCommerce).",
                            approve="🔁 Try again", reject="Give up")
            return "failed"
        self._set(oid, fulfil_state="submitted", supplier_ref=ref, submitted_ts=time.time(), last_error=None)
        self._woo_safe(lambda: self.woo.add_note(oid, f"Sent to Qikink ({self.qk.mode}), ref {ref}."))
        self.n.event(f"submitted-{oid}", "routine", f"Order #{r['number']} sent to Qikink", ref)
        return "sent"

    def retry_pending(self):
        n = 0
        for r in self.db.q("SELECT woo_id, fulfil_state FROM orders WHERE status='processing' AND "
                           "fulfil_state IN ('retry','submitting','waiting-supplier','payment-wait')"):
            if r["fulfil_state"] == "waiting-supplier" and not self.qk.enabled:
                continue
            n += 1
            if r["fulfil_state"] == "payment-wait":
                self.verify_and_fulfil(r["woo_id"])
            else:
                self.submit(r["woo_id"])
        return n

    # ------------------------------------------------------------- shipping
    def shipments(self):
        """Poll Qikink for every open shipment; update the store and the customer."""
        if not self.qk.enabled:
            return {"skipped": "Qikink keys not set"}
        done = 0
        for r in self.db.q("SELECT * FROM orders WHERE fulfil_state IN ('submitted','shipped')"):
            oid, num = r["woo_id"], r["number"]
            try:
                o = self.qk.find_order(qikink.order_number(num))
            except qikink.QikinkError as e:
                self.n.event(f"qikink-poll-{int(time.time() // 3600)}", "warning",
                             "Cannot read shipping status from Qikink", str(e)[:200], kind="supplier")
                break
            state, courier, awb, url = qikink.shipment_of(o) if o else ("missing", "", "", "")
            done += 1
            if state == "missing":
                self.n.event(f"qikink-missing-{oid}", "critical", f"Order #{num} not found at Qikink",
                             f"It was sent as {qikink.order_number(num)} (ref {r['supplier_ref']}). "
                             "Check the Qikink dashboard.", kind="supplier")
            elif state in ("shipped", "delivered") and r["fulfil_state"] == "submitted" and awb:
                self._set(oid, fulfil_state="shipped", tracking=f"{courier} {awb}".strip(), shipped_ts=time.time())
                self._woo_safe(lambda: self.woo.add_note(
                    oid, f"Your order has shipped{' with ' + courier if courier else ''}. Tracking number: {awb}."
                         + (f" Track it here: {url}" if url else "") + " Delivery usually takes 2–5 working days.",
                    customer=True))
                self._woo_safe(lambda: self.woo.set_status(oid, "completed"))
            if state == "delivered":
                self._set(oid, fulfil_state="delivered")
                self.n.event(f"delivered-{oid}", "routine", f"Order #{num} delivered")
            elif state == "rto":
                self._set(oid, fulfil_state="rto")
                self.n.event(f"rto-{oid}", "warning", f"Order #{num} is returning to origin (RTO)",
                             "The parcel was not delivered and is going back to Qikink. You pay return "
                             "shipping. Log it with /expense <amount> rto once Qikink shows the charge.",
                             kind="shipping")
            elif state == "cancelled":
                self._set(oid, fulfil_state="failed", last_error="cancelled at Qikink")
                self.n.event(f"qk-cancel-{oid}", "critical", f"Qikink cancelled order #{num}",
                             "Check the reason in the Qikink dashboard; the customer may need a refund.",
                             kind="supplier")
            elif r["fulfil_state"] == "submitted" and r["submitted_ts"] is not None and time.time() - r["submitted_ts"] \
                    > self.cfg.ship_delay_days * 86400:
                self.n.event(f"ship-late-{oid}", "warning", f"Order #{num} not shipped after "
                             f"{self.cfg.ship_delay_days} days", "Ask Qikink support about it.", kind="shipping")
            elif r["fulfil_state"] == "shipped" and r["shipped_ts"] is not None and time.time() - r["shipped_ts"] \
                    > self.cfg.deliver_delay_days * 86400:
                self.n.event(f"deliver-late-{oid}", "warning", f"Order #{num} not delivered after "
                             f"{self.cfg.deliver_delay_days} days", f"Tracking: {r['tracking'] or ''}",
                             kind="shipping")
        return {"checked": done}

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
            if kind in ("risk", "cod", "retry"):
                oid = int(ref)
                if yes:
                    self._set(oid, attempts=0)
                    return f"Supplier: {self.submit(oid)}."
                if kind == "retry":
                    return self._ask_refund(oid, "The supplier order failed and you chose to give up.")
                self._set(oid, fulfil_state="cancelled")
                self._woo_safe(lambda: self.woo.set_status(oid, "cancelled"))
                if self._row(oid)["payment_method"] != "cod":
                    self._ask_refund(oid, "You cancelled a paid order.")
                return "Order cancelled in the store."
            if kind == "price" and not yes:
                self._woo_safe(lambda: self.woo.set_stock(int(ref), False))
                return "Product paused (shown as out of stock)."
            if kind == "refund" and yes:
                self._set(int(ref), fulfil_state="refund-pending")
        except Exception as e:
            log.exception("decision follow-up failed")
            return f"Recorded, but the follow-up failed: {e}"
        return "Recorded."

    def _ask_refund(self, oid, why):
        r = self._row(oid)
        self.n.approval(f"refund-{oid}", "refund", oid, f"Refund order #{r['number']} (₹{r['total']:.0f})?",
                        f"{why} Refund it yourself in WooCommerce → Orders → Refund (Razorpay sends the money "
                        "back). Approve once done. The bot never refunds by itself.",
                        approve="✅ Refunded", reject="Not yet")
        return "A refund reminder has been sent."

    def _woo_safe(self, fn):
        if self.woo.enabled:
            fn()

    def track(self, number, courier, awb):
        """Manual fallback if tracking ever has to be entered by hand."""
        r = self.db.q("SELECT woo_id FROM orders WHERE number=?", (str(number),))
        if not r:
            return "No order with that number."
        oid = r[0]["woo_id"]
        self._set(oid, tracking=f"{courier} {awb}", fulfil_state="shipped", shipped_ts=time.time())
        self._woo_safe(lambda: self.woo.add_note(
            oid, f"Your order has shipped with {courier}. Tracking number: {awb}. "
                 "Delivery usually takes 2–5 working days.", customer=True))
        self._woo_safe(lambda: self.woo.set_status(oid, "completed"))
        return (f"Order #{number}: tracking saved, order completed and a shipping email sent to the customer"
                + ("." if os.environ.get("SMTP_USER") else " — BUT email is not set up yet, so it will not arrive."))

    # -------------------------------------------------------------- inventory
    def inventory(self):
        report = []
        for p in self.products:
            if str(p.get("supplier", "deodap")).lower() != "deodap":
                report.append({"handle": p.get("qikink_sku"), "available": True, "price": p["supplier_cost_inr"],
                               "note": "print-on-demand: no stock to sync"})
                continue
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
        if self.qk.enabled:
            try:
                self.qk._token_get(force=self.db.get("qk_health_n", "0") == "0")
                checks["Supplier API (Qikink)"] = True
            except Exception:
                checks["Supplier API (Qikink)"] = False
            self.db.set("qk_health_n", (int(self.db.get("qk_health_n", "0")) + 1) % 12)  # real login hourly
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
        # GST is only owed once registered; then it is part of the price, not profit
        gst = (rev - refunds) * self.cfg.gst_rate_pct / (100 + self.cfg.gst_rate_pct) if self.cfg.gst_rate_pct else 0
        gross = rev - refunds - cost - gst
        net = gross - fees - sum(exp.values())
        return {"orders": n, "revenue": rev, "refunds": refunds, "product_and_shipping_cost": cost,
                "gst_in_sales_est": gst, "gross_margin": gross, "gateway_fees_est": fees,
                "expenses": exp, "net_profit": net, "cash_est": self.cfg.starting_capital + net}

    def daily_report(self):
        today = now_local(self.cfg).date()
        start = dt.datetime(today.year, today.month, today.day, tzinfo=dt.timezone.utc).timestamp() - self.cfg.tz_offset_min * 60
        f = self.finance(start)
        pending = self.db.q("SELECT COUNT(*) c FROM approvals WHERE status='pending'")[0]["c"]
        unshipped = self.db.q("SELECT COUNT(*) c FROM orders WHERE status IN ('processing','completed') "
                              "AND fulfil_state IN ('new','review','retry','failed','submitting','submitted',"
                              "'waiting-supplier','payment-wait')")[0]["c"]
        body = (f"Orders today: {f['orders']}\nRevenue: ₹{f['revenue']:.0f}\n"
                f"Gross margin (after product+shipping, refunds): ₹{f['gross_margin']:.0f}\n"
                f"Net profit today (after fees, ads, expenses): ₹{f['net_profit']:.0f}\n"
                f"Waiting for you: {pending} approval(s); orders not yet shipped: {unshipped}"
                + (f"\nGST in sales (est.): ₹{f['gst_in_sales_est']:.0f}" if f.get("gst_in_sales_est") else ""))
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


def _skus(p):
    """[(sku, extra_fields)] for a store product; empty if not linked to Qikink yet."""
    if p.get("qikink_items"):
        out = [(i.get("sku"), i.get("qikink_line") or {}) for i in p["qikink_items"]]
        return out if all(sku for sku, _ in out) else []
    return [(p["qikink_sku"], p.get("qikink_line") or {})] if p.get("qikink_sku") else []


def _ts(iso):
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "")).replace(tzinfo=dt.timezone.utc).timestamp()
    except Exception:
        return 0
