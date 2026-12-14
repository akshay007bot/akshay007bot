"""Run: cd dropship/ops && python -m unittest -v"""
import json
import os
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ops.config import Config
from ops.main import build, make_handler

OWNER = 111
PRODUCTS = [{"name": "Chai Mug", "supplier": "qikink", "qikink_sku": "MUG-CHAI-01",
             "supplier_cost_inr": 226, "sell_price_inr": 799, "woo_product_id": 10},
            {"name": "Couple Mugs", "supplier": "qikink", "supplier_cost_inr": 333.7, "sell_price_inr": 599,
             "ship_inr": 100, "woo_product_id": 11,
             "qikink_items": [{"sku": "MUG-ADRAK"}, {"sku": "MUG-ELAICHI"}]}]


class FakeQikink:
    """Stands in for sandbox.qikink.com with the request shapes we verified."""

    def __init__(self):
        self.orders, self.creates, self.logins = {}, [], 0
        self.fail_create = 0      # next N creates return HTTP 500
        self.wallet_empty = False
        self.valid_token = None
        me = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def _authed(self):
                return self.headers.get("Accesstoken") == me.valid_token and self.headers.get("ClientId") == "cid"

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
                if self.path == "/api/token":
                    f = urllib.parse.parse_qs(raw)
                    if f.get("ClientId") == ["cid"] and f.get("client_secret") == ["csecret"]:
                        me.logins += 1
                        me.valid_token = f"tok{me.logins}"
                        return self._send(200, {"ClientId": "cid", "Accesstoken": me.valid_token})
                    return self._send(401, {"message": "Invalid client_id or client_secret"})
                if not self._authed():
                    return self._send(401, {"message": "Unauthorized"})
                if self.path == "/api/order/create":
                    if me.wallet_empty:
                        return self._send(400, {"status": False, "message": "Insufficient wallet balance"})
                    if me.fail_create:
                        me.fail_create -= 1
                        return self._send(500, {"message": "server error"})
                    body = json.loads(raw)
                    me.creates.append(body)
                    me.orders[body["order_number"]] = {"order_number": body["order_number"],
                                                       "order_id": 5000 + len(me.creates), "status": "Processing"}
                    return self._send(200, {"status": True, "order_id": 5000 + len(me.creates)})
                self._send(404, {})

            def do_GET(self):
                if not self._authed():
                    return self._send(401, {"message": "Unauthorized"})
                u = urllib.parse.urlparse(self.path)
                num = urllib.parse.parse_qs(u.query).get("order_number", [""])[0]
                if u.path == "/api/order":
                    return self._send(200, [me.orders[num]] if num in me.orders else [])
                self._send(404, {})

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_port}"


class FakeTG:
    def __init__(self):
        self.sent, self.cleared, self.n = [], [], 0

    enabled = True

    def send(self, text, buttons=None):
        self.n += 1
        self.sent.append((text, buttons))
        return {"message_id": self.n}

    def answer_callback(self, cid, text):
        pass

    def clear_buttons(self, mid, note):
        self.cleared.append(mid)


class FakeWoo:
    enabled = True

    def __init__(self):
        self.calls = []
        self.orders = []

    def orders_modified_since(self, after):
        return self.orders

    def add_note(self, oid, note, customer=False):
        self.calls.append(("note", oid, customer))

    def set_status(self, oid, st):
        self.calls.append(("status", oid, st))

    def set_stock(self, pid, ok):
        self.calls.append(("stock", pid, ok))

    def _call(self, *a, **k):
        return []


def order(oid=1, status="processing", pm="razorpay", txn="pay_ABC123", total="799.00", pin="560001",
          phone=None):
    phone = phone or f"+91 98{oid:08d}"  # different buyer per order unless a test says otherwise
    return {"id": oid, "number": str(1000 + oid), "status": status, "total": total,
            "shipping_total": "0", "payment_method": pm, "transaction_id": txn,
            "date_created_gmt": "2026-12-08T10:00:00", "date_modified_gmt": f"2026-12-08T10:0{oid}:00",
            "line_items": [{"name": "Chai Mug", "quantity": 1, "product_id": 10, "total": total}],
            "refunds": [], "shipping": {"first_name": "Test", "last_name": "Buyer", "address_1": "12 Test Street",
                                        "city": "Bengaluru", "state": "KA", "postcode": pin,
                                        "phone": phone}, "billing": {"email": "buyer@example.com"}}


class OpsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.qk = FakeQikink()
        os.environ.update({"QIKINK_CLIENT_ID": "cid", "QIKINK_CLIENT_SECRET": "csecret",
                           "QIKINK_BASE_URL": self.qk.url, "FULFIL_MAX_ATTEMPTS": "3"})
        os.environ.update({"OPS_DB": os.path.join(self.tmp.name, "t.db"), "TELEGRAM_OWNER_ID": str(OWNER),
                           "TELEGRAM_BOT_TOKEN": "x", "OPS_TOKEN": "secret", "BACKUP_DIR": "/nonexistent",
                           "STORE_PUBLIC_URL": "http://127.0.0.1:9", "N8N_HEALTH_URL": "http://127.0.0.1:9"})
        self.cfg, self.db, _, self.jobs, self.bot = build(Config(), PRODUCTS)
        self.tg = FakeTG()
        self.woo = FakeWoo()
        self.jobs.n.tg = self.tg
        self.bot.tg = self.tg
        self.jobs.woo = self.woo

    def tearDown(self):
        self.qk.srv.shutdown()
        self.tmp.cleanup()

    def state(self, oid=1):
        return self.db.q("SELECT fulfil_state FROM orders WHERE woo_id=?", (oid,))[0]["fulfil_state"]

    def msg(self, text, uid=OWNER):
        return self.bot.handle_update({"message": {"text": text, "from": {"id": uid},
                                                   "chat": {"type": "private"}}})

    def test_only_owner_is_obeyed(self):
        self.assertIsNone(self.msg("/orders", uid=999))
        self.assertIn("someone else", self.tg.sent[-1][0].lower())
        self.msg("/orders", uid=999)  # second attempt same day: no second alert
        self.assertEqual(len(self.tg.sent), 1)
        self.assertIn("No orders", self.msg("/orders"))

    def test_paid_order_goes_to_qikink_exactly_once(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.jobs.sync_orders()  # same data again must not duplicate
        self.assertEqual(len(self.qk.creates), 1)
        c = self.qk.creates[0]
        self.assertEqual(c["order_number"], "RW1001")
        self.assertEqual(c["gateway"], "Prepaid")
        self.assertEqual(c["line_items"][0]["sku"], "MUG-CHAI-01")
        self.assertEqual(c["shipping_address"]["phone"], "9800000001")  # +91 stripped
        self.assertEqual(c["shipping_address"]["zip"], "560001")
        self.assertEqual(self.state(), "submitted")
        self.assertEqual(self.db.q("SELECT COUNT(*) c FROM approvals")[0]["c"], 0)
        self.assertEqual(self.tg.sent, [])  # successful orders are silent
        self.assertIn(("note", 1, False), self.woo.calls)

    def test_couple_set_becomes_two_qikink_items(self):
        o = order()
        o["line_items"] = [{"name": "Couple Mugs", "quantity": 1, "product_id": 11, "total": "599"}]
        self.woo.orders = [o]
        self.jobs.sync_orders()
        lines = self.qk.creates[0]["line_items"]
        self.assertEqual([l["sku"] for l in lines], ["MUG-ADRAK", "MUG-ELAICHI"])
        self.assertEqual(lines[0]["price"], "300")
        self.assertAlmostEqual(self.jobs.finance(0)["product_and_shipping_cost"], 333.7 + 100)

    def test_crash_after_send_never_creates_twice(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.jobs._set(1, fulfil_state="submitting")  # as if we crashed before saving the reply
        self.jobs.retry_pending()
        self.assertEqual(len(self.qk.creates), 1)
        self.assertEqual(self.state(), "submitted")

    def test_bad_address_held_for_approval_then_sent(self):
        self.woo.orders = [order(pin="12345")]
        self.jobs.sync_orders()
        self.assertEqual(self.qk.creates, [])
        a = self.db.q("SELECT * FROM approvals")[0]
        self.assertEqual(a["kind"], "risk")
        self.assertIn("PIN", self.tg.sent[0][0])
        self.assertIn("sent", self.jobs.decide(a["id"], True))
        self.assertEqual(len(self.qk.creates), 1)

    def test_duplicate_buyer_and_spend_limit_are_flagged(self):
        self.woo.orders = [order(1, phone="9811111111"), order(2, phone="9811111111")]
        self.jobs.sync_orders()
        self.assertEqual(len(self.qk.creates), 1)
        self.assertIn("possible duplicate", self.tg.sent[0][0])
        self.jobs.cfg.daily_supplier_limit_inr = 300
        self.woo.orders = [order(3)]
        self.jobs.sync_orders()
        self.assertIn("spend limit", self.tg.sent[-1][0])
        self.assertEqual(len(self.qk.creates), 1)

    def test_unverified_payment_blocks_shipping(self):
        self.woo.orders = [order(txn="")]
        self.jobs.sync_orders()
        self.assertEqual(self.qk.creates, [])
        self.assertIn("payment not verified", self.tg.sent[0][0])

    def test_razorpay_amount_mismatch_blocks_shipping(self):
        from ops import risk
        self.cfg.razorpay_key_id, self.cfg.razorpay_key_secret = "rzp_test_x", "y"
        orig = risk.http.request
        risk.http.request = lambda *a, **k: (200, {"status": "captured", "amount": 100, "currency": "INR"})
        try:
            self.woo.orders = [order()]
            self.jobs.sync_orders()
        finally:
            risk.http.request = orig
        self.assertEqual(self.qk.creates, [])
        self.assertEqual(self.state(), "payment-failed")
        self.assertIn("amount mismatch", self.tg.sent[0][0])

    def test_double_tap_does_nothing_twice(self):
        self.woo.orders = [order(pin="1")]
        self.jobs.sync_orders()
        aid = self.db.q("SELECT id FROM approvals")[0]["id"]
        cb = {"callback_query": {"id": "c1", "data": f"a:{aid}:yes", "from": {"id": OWNER},
                                 "message": {"message_id": 1, "chat": {"type": "private"}}}}
        self.assertIn("sent", self.bot.handle_update(cb).lower())
        self.assertIn("Already", self.bot.handle_update(cb))
        self.assertEqual(len(self.qk.creates), 1)

    def test_cod_needs_confirmation_then_goes_as_cod(self):
        self.woo.orders = [order(1, pm="cod", txn=""), order(2, pm="cod", txn="")]
        self.jobs.sync_orders()
        self.assertEqual(self.qk.creates, [])
        a1, a2 = self.db.q("SELECT * FROM approvals ORDER BY id")
        self.assertEqual(a1["kind"], "cod")
        self.jobs.decide(a1["id"], True)
        self.assertEqual(self.qk.creates[0]["gateway"], "COD")
        self.jobs.decide(a2["id"], False)
        self.assertIn(("status", 2, "cancelled"), self.woo.calls)
        self.assertEqual(len(self.qk.creates), 1)

    def test_supplier_outage_retries_then_asks_but_never_refunds(self):
        self.qk.fail_create = 99
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.assertEqual(self.state(), "retry")
        self.jobs.retry_pending()
        self.jobs.retry_pending()  # 3rd attempt = limit
        self.assertEqual(self.state(), "failed")
        a = self.db.q("SELECT * FROM approvals WHERE kind='retry'")
        self.assertEqual(len(a), 1)
        self.jobs.retry_pending()  # failed orders are not retried silently
        self.assertEqual(len(self.db.q("SELECT * FROM approvals")), 1)
        self.jobs.decide(a[0]["id"], False)
        self.assertEqual([r["kind"] for r in self.db.q("SELECT kind FROM approvals")], ["retry", "refund"])
        self.assertFalse([c for c in self.woo.calls if "refund" in str(c)])

    def test_supplier_recovers_after_outage(self):
        self.qk.fail_create = 1
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.jobs.sync_orders()
        self.assertEqual(self.state(), "submitted")
        self.assertEqual(len(self.qk.creates), 1)

    def test_empty_wallet_alerts_and_waits(self):
        self.qk.wallet_empty = True
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.assertEqual(self.state(), "retry")
        self.assertIn("wallet", self.tg.sent[0][0].lower())
        self.assertIn("never pay", self.tg.sent[0][0])
        self.qk.wallet_empty = False
        self.jobs.retry_pending()
        self.assertEqual(self.state(), "submitted")

    def test_expired_token_logs_in_again(self):
        self.woo.orders = [order(1)]
        self.jobs.sync_orders()
        self.qk.valid_token = "rotated"  # server forgets our token
        self.woo.orders = [order(2)]
        self.jobs.sync_orders()
        self.assertEqual(len(self.qk.creates), 2)
        self.assertEqual(self.qk.logins, 2)

    def test_not_connected_waits_then_sends(self):
        self.jobs.qk.cfg.qikink_client_id = ""
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.assertEqual(self.state(), "waiting-supplier")
        self.assertIn("Supplier not connected", self.tg.sent[0][0])
        self.jobs.qk.cfg.qikink_client_id = "cid"
        self.jobs.sync_orders()
        self.assertEqual(self.state(), "submitted")

    def test_tracking_reaches_customer_then_delivery_and_rto(self):
        self.woo.orders = [order(1), order(2)]
        self.jobs.sync_orders()
        self.qk.orders["RW1001"].update({"status": "Shipped", "shipping": {"courier_name": "Delhivery",
                                                                            "awb": "AWB999"}})
        self.jobs.shipments()
        self.jobs.shipments()  # no duplicate emails
        self.assertEqual(self.woo.calls.count(("note", 1, True)), 1)
        self.assertIn(("status", 1, "completed"), self.woo.calls)
        self.assertEqual(self.state(1), "shipped")
        self.qk.orders["RW1001"]["status"] = "Delivered"
        self.qk.orders["RW1002"].update({"status": "RTO Initiated", "awb": "AWB2"})
        self.jobs.shipments()
        self.assertEqual(self.state(1), "delivered")
        self.assertEqual(self.state(2), "rto")
        self.assertIn("RTO", self.tg.sent[-1][0])
        self.assertIn("RTO", self.msg("/shipping"))

    def test_late_shipment_is_escalated(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.jobs._set(1, submitted_ts=0)
        self.jobs.shipments()
        self.assertIn("not shipped after", self.tg.sent[-1][0])

    def test_cancel_after_sent_asks_owner(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.woo.orders = [order(status="cancelled")]
        self.jobs.sync_orders()
        self.assertIn("Qikink dashboard", self.tg.sent[-1][0])

    def test_track_emails_customer(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        r = self.msg("/track 1001 Delhivery AWB123")
        self.assertIn("shipping email", r)
        self.assertIn(("note", 1, True), self.woo.calls)
        self.assertIn(("status", 1, "completed"), self.woo.calls)

    def test_profit_separates_revenue_margin_net(self):
        self.woo.orders = [order(1), order(2, total="549.00"), order(3, pm="cod", txn="", total="500.00")]
        self.jobs.sync_orders()
        self.msg("/expense 100 ads test boost")
        f = self.jobs.finance(0)
        self.assertEqual(f["revenue"], 1848)
        cost = 3 * (226 + 50) + 40.12  # COD adds Qikink's COD fee
        self.assertAlmostEqual(f["product_and_shipping_cost"], cost)
        self.assertAlmostEqual(f["gross_margin"], 1848 - cost)
        self.assertAlmostEqual(f["net_profit"], 1848 - cost - 1348 * 0.0236 - 100, places=2)
        self.assertIn("Net profit", self.msg("/profit"))

    def test_health_alerts_once_after_two_failures_then_recovers(self):
        self.jobs._transition("Website", False)
        self.assertEqual(len(self.tg.sent), 0)
        self.jobs._transition("Website", False)
        self.jobs._transition("Website", False)
        self.assertEqual(len(self.tg.sent), 1)
        self.assertIn("Website problem", self.tg.sent[0][0])
        self.jobs._transition("Website", True)
        self.assertIn("recovered", self.tg.sent[1][0])

    def test_routine_events_are_silent(self):
        self.jobs.n.event("r1", "routine", "all good")
        self.assertEqual(self.tg.sent, [])

    def test_scheduler_watchdog(self):
        self.db.set("last_job_ts", 0)
        self.jobs.watchdog()
        self.jobs.watchdog()
        self.assertEqual(len(self.tg.sent), 1)
        self.jobs.touch()
        self.assertIn("running again", self.tg.sent[-1][0])

    def test_inventory_hides_out_of_stock(self):
        from ops import supplier
        self.jobs.products = [{"name": "Blender", "supplier_handle": "blender", "supplier_cost_inr": 226,
                               "sell_price_inr": 799, "woo_product_id": 10}]
        orig = supplier.deodap_status
        supplier.deodap_status = lambda h: {"available": False, "price": 226.0, "title": "", "url": ""}
        try:
            self.jobs.inventory()
            self.jobs.inventory()
        finally:
            supplier.deodap_status = orig
        self.assertEqual(self.woo.calls, [("stock", 10, False)])
        self.assertIn("out of stock", self.tg.sent[0][0])

    def test_api_requires_token(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.cfg, self.jobs))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{srv.server_port}/jobs/content"
        with self.assertRaises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(urllib.request.Request(url, data=b"{}", method="POST"))
        self.assertEqual(e.exception.code, 401)
        req = urllib.request.Request(url, data=b"{}", method="POST", headers={"X-Ops-Token": "secret"})
        self.assertTrue(json.load(urllib.request.urlopen(req))["ok"])
        srv.shutdown()


if __name__ == "__main__":
    unittest.main()
