"""Entry point: internal job API (for n8n) + Telegram polling + watchdog."""
import hmac
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .bot import Bot
from .config import Config
from .db import DB
from .jobs import Jobs
from .notify import Notifier
from .telegram import Telegram
from .woo import Woo

log = logging.getLogger("ops")


def build(cfg=None, products=None):
    cfg = cfg or Config()
    db = DB(cfg.db_path)
    tg = Telegram(cfg)
    n = Notifier(db, tg)
    jobs = Jobs(cfg, db, n, Woo(cfg), products)
    return cfg, db, tg, jobs, Bot(cfg, db, tg, jobs)


def make_handler(cfg, jobs):
    lock = threading.Lock()  # one job at a time: no double processing
    routes = {"/jobs/sync-orders": jobs.sync_orders, "/jobs/inventory": jobs.inventory,
              "/jobs/health": jobs.health, "/jobs/shipments": jobs.shipments, "/jobs/daily-report": jobs.daily_report,
              "/jobs/content": jobs.content_ideas}

    class H(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            log.debug(fmt, *a)

        def _send(self, code, obj):
            body = json.dumps(obj, default=str).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/healthz":
                return self._send(200, {"ok": True})
            self._send(404, {"error": "not found"})

        def do_POST(self):
            token = self.headers.get("X-Ops-Token", "")
            if not cfg.ops_token or not hmac.compare_digest(token, cfg.ops_token):
                return self._send(401, {"error": "unauthorized"})
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}") if length else {}
            if self.path == "/event":  # used by n8n's error workflow and custom flows
                ok = jobs.n.event(str(payload.get("key"))[:200], payload.get("severity", "warning"),
                                  str(payload.get("title", "Automation event"))[:200],
                                  str(payload.get("body", ""))[:1500], kind=payload.get("kind", "n8n"))
                jobs.touch()
                return self._send(200, {"new": ok})
            fn = routes.get(self.path)
            if not fn:
                return self._send(404, {"error": "not found"})
            with lock:
                jobs.touch()
                try:
                    return self._send(200, {"ok": True, "result": fn()})
                except Exception as e:
                    log.exception("job failed")
                    jobs.n.event(f"job-fail-{self.path}-{e.__class__.__name__}", "critical",
                                 f"Automation job failed: {self.path}", str(e)[:300], kind="failure")
                    return self._send(500, {"ok": False, "error": str(e)[:300]})
    return H


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    cfg, db, tg, jobs, bot = build()
    stop = threading.Event()
    if tg.enabled:
        threading.Thread(target=bot.poll_forever, args=(stop,), daemon=True).start()
    else:
        log.warning("TELEGRAM_BOT_TOKEN / TELEGRAM_OWNER_ID not set: bot disabled")

    def watchdog():
        while not stop.wait(300):
            try:
                jobs.watchdog()
            except Exception:
                log.exception("watchdog")
    threading.Thread(target=watchdog, daemon=True).start()
    srv = ThreadingHTTPServer((cfg.listen_host, cfg.listen_port), make_handler(cfg, jobs))
    log.info("ops listening on %s:%s", cfg.listen_host, cfg.listen_port)
    srv.serve_forever()


if __name__ == "__main__":
    main()
