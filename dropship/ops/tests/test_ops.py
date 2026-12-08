"""Run: cd dropship/ops && python -m unittest -v"""
import json
import os
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from ops.config import Config
from ops.main import build, make_handler

OWNER = 111
PRODUCTS = [{"name": "Blender", "supplier_handle": "blender", "supplier_url": "https://x/blender",
             "supplier_cost_inr": 226, "sell_price_inr": 799, "woo_product_id": 10}]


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


def order(oid=1, status="processing", pm="razorpay", txn="pay_ABC", total="799.00"):
    return {"id": oid, "number": str(1000 + oid), "status": status, "total": total,
            "shipping_total": "0", "payment_method": pm, "transaction_id": txn,
            "date_created_gmt": "2026-12-08T10:00:00", "date_modified_gmt": f"2026-12-08T10:0{oid}:00",
            "line_items": [{"name": "Blender", "quantity": 1, "product_id": 10, "total": total}],
            "refunds": [], "shipping": {"first_name": "Asha", "last_name": "K", "address_1": "1 MG Rd",
                                        "city": "Bengaluru", "state": "KA", "postcode": "560001",
                                        "phone": "9000000000"}, "billing": {}}


class OpsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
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
        self.tmp.cleanup()

    def msg(self, text, uid=OWNER):
        return self.bot.handle_update({"message": {"text": text, "from": {"id": uid},
                                                   "chat": {"type": "private"}}})

    def test_only_owner_is_obeyed(self):
        self.assertIsNone(self.msg("/orders", uid=999))
        self.assertIn("someone else", self.tg.sent[-1][0].lower())
        self.msg("/orders", uid=999)  # second attempt same day: no second alert
        self.assertEqual(len(self.tg.sent), 1)
        self.assertIn("No orders", self.msg("/orders"))

    def test_paid_order_creates_single_fulfilment_request(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.jobs.sync_orders()  # same data again must not duplicate
        approvals = self.db.q("SELECT * FROM approvals")
        self.assertEqual(len(approvals), 1)
        self.assertEqual(approvals[0]["kind"], "fulfil")
        self.assertIn("https://x/blender", self.tg.sent[0][0])
        self.assertIn("560001", self.tg.sent[0][0])

    def test_unverified_payment_blocks_shipping(self):
        self.woo.orders = [order(txn="")]
        self.jobs.sync_orders()
        self.assertEqual(self.db.q("SELECT COUNT(*) c FROM approvals")[0]["c"], 0)
        self.assertIn("payment not verified", self.tg.sent[0][0])

    def test_double_tap_does_nothing_twice(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        aid = self.db.q("SELECT id FROM approvals")[0]["id"]
        cb = {"callback_query": {"id": "c1", "data": f"a:{aid}:yes", "from": {"id": OWNER},
                                 "message": {"message_id": 1, "chat": {"type": "private"}}}}
        self.assertIn("placed", self.bot.handle_update(cb).lower())
        self.assertIn("Already", self.bot.handle_update(cb))
        self.assertEqual([c for c in self.woo.calls if c[0] == "note"], [("note", 1, False)])

    def test_cod_reject_cancels(self):
        self.woo.orders = [order(pm="cod", txn="")]
        self.jobs.sync_orders()
        a = self.db.q("SELECT * FROM approvals")[0]
        self.assertEqual(a["kind"], "cod")
        self.jobs.decide(a["id"], False)
        self.assertIn(("status", 1, "cancelled"), self.woo.calls)

    def test_unfulfillable_asks_refund_but_never_refunds(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        self.jobs.decide(1, False)
        kinds = [r["kind"] for r in self.db.q("SELECT kind FROM approvals")]
        self.assertEqual(kinds, ["fulfil", "refund"])
        self.jobs.decide(2, True)
        self.assertFalse([c for c in self.woo.calls if "refund" in str(c)])

    def test_track_emails_customer(self):
        self.woo.orders = [order()]
        self.jobs.sync_orders()
        r = self.msg("/track 1001 Delhivery AWB123")
        self.assertIn("shipping email", r)
        self.assertIn(("note", 1, True), self.woo.calls)
        self.assertIn(("status", 1, "completed"), self.woo.calls)

    def test_profit_separates_revenue_margin_net(self):
        self.woo.orders = [order(1), order(2, total="549.00")]
        self.jobs.sync_orders()
        self.msg("/expense 100 ads test boost")
        f = self.jobs.finance(0)
        self.assertEqual(f["revenue"], 1348)
        self.assertEqual(f["product_and_shipping_cost"], 2 * (226 + 49))
        self.assertAlmostEqual(f["gross_margin"], 1348 - 550)
        self.assertAlmostEqual(f["net_profit"], 1348 - 550 - 1348 * 0.0236 - 100, places=2)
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
