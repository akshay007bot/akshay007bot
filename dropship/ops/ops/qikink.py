"""Qikink print-on-demand API: the supplier that prints, packs and ships each order.

Verified against sandbox.qikink.com on 8 Dec 2026:
  POST /api/token (form: ClientId, client_secret) -> {"Accesstoken": ...}
  POST /api/order/create, GET /api/order  (headers ClientId + Accesstoken)
The exact response fields for orders/tracking were not documented publicly, so
parsing below is deliberately tolerant and must be confirmed in the sandbox
test (docs/CHECKLIST.md, "Qikink sandbox").
"""
import logging
import re
import time

from . import http

log = logging.getLogger("qikink")
SANDBOX = "https://sandbox.qikink.com"
LIVE = "https://api.qikink.com"
TOKEN_TTL = 50 * 60  # refresh well before any plausible expiry; 401 also forces a refresh


class QikinkError(Exception):
    def __init__(self, msg, retryable=True, wallet=False):
        super().__init__(msg)
        self.retryable, self.wallet = retryable, wallet


def order_number(woo_number):
    """Our idempotency key at Qikink: max 15 chars, letters/digits only."""
    return ("RW" + re.sub(r"[^A-Za-z0-9]", "", str(woo_number)))[:15]


class Qikink:
    def __init__(self, cfg):
        self.cfg = cfg
        self.base = (cfg.qikink_base or (LIVE if cfg.qikink_live else SANDBOX)).rstrip("/")
        self._token, self._token_ts = None, 0

    @property
    def enabled(self):
        return bool(self.cfg.qikink_client_id and self.cfg.qikink_secret)

    @property
    def mode(self):
        return "LIVE" if self.base == LIVE else ("sandbox" if self.base == SANDBOX else self.base)

    def _token_get(self, force=False):
        if self._token and not force and time.time() - self._token_ts < TOKEN_TTL:
            return self._token
        try:
            _, r = http.request("POST", f"{self.base}/api/token", timeout=30,
                                form={"ClientId": self.cfg.qikink_client_id,
                                      "client_secret": self.cfg.qikink_secret})
        except http.HTTPError as e:
            raise QikinkError(f"Qikink login failed ({e.status}). Check QIKINK_CLIENT_ID/SECRET.",
                              retryable=e.status >= 500)
        tok = isinstance(r, dict) and (r.get("Accesstoken") or r.get("AccessToken") or r.get("access_token"))
        if not tok:
            raise QikinkError(f"Qikink login gave no token: {str(r)[:200]}")
        self._token, self._token_ts = tok, time.time()
        return tok

    def _call(self, method, path, params=None, body=None, _retry=True):
        headers = {"ClientId": self.cfg.qikink_client_id, "Accesstoken": self._token_get()}
        try:
            _, r = http.request(method, f"{self.base}{path}", params=params, body=body,
                                headers=headers, timeout=45)
            return r
        except http.HTTPError as e:
            if e.status == 401 and _retry:  # token expired: log in again once
                self._token_get(force=True)
                return self._call(method, path, params, body, _retry=False)
            low = e.body.lower()
            wallet = "wallet" in low or "balance" in low or "insufficient" in low
            raise QikinkError(f"Qikink {method} {path} -> {e.status}: {e.body[:300]}",
                              retryable=e.status >= 500 or e.status == 429, wallet=wallet)
        except (OSError, ValueError) as e:  # network trouble: try again next run
            raise QikinkError(f"Qikink unreachable: {e}")

    def find_order(self, number):
        """Return the Qikink order for our order number, or None. Used before every create
        so a crash between 'sent' and 'saved' can never produce a second shipment."""
        r = self._call("GET", "/api/order", params={"order_number": number})
        for o in _as_list(r):
            if str(o.get("order_number", "")).strip() == number:
                return o
        return None

    def create_order(self, payload):
        r = self._call("POST", "/api/order/create", body=payload)
        if isinstance(r, dict) and (r.get("status") in (False, "false", "error") or r.get("error")):
            raise QikinkError(f"Qikink refused the order: {str(r)[:300]}", retryable=False,
                              wallet="wallet" in str(r).lower() or "balance" in str(r).lower())
        return r


def _as_list(r):
    if isinstance(r, list):
        return [x for x in r if isinstance(x, dict)]
    if isinstance(r, dict):
        for k in ("data", "orders", "order", "result"):
            if k in r:
                return _as_list(r[k])
        return [r]
    return []


def ref_of(r, default=""):
    for o in _as_list(r):
        for k in ("order_id", "id", "qikink_order_id", "order_number"):
            if o.get(k):
                return str(o[k])
    return default


def shipment_of(o):
    """(state, courier, awb, tracking_url) from a Qikink order, whatever the field names are."""
    flat = {}

    def walk(d):
        for k, v in d.items():
            if isinstance(v, dict):
                walk(v)
            elif isinstance(v, list):
                for x in v:
                    if isinstance(x, dict):
                        walk(x)
            elif v not in (None, ""):
                flat.setdefault(k.lower(), str(v))
    walk(o or {})
    awb = next((flat[k] for k in ("awb", "awb_number", "awb_no", "tracking_number", "waybill") if k in flat), "")
    courier = next((flat[k] for k in ("courier", "courier_name", "shipping_partner", "carrier") if k in flat), "")
    url = next((flat[k] for k in ("tracking_url", "tracking_link", "track_url") if k in flat), "")
    raw = " ".join(flat.get(k, "") for k in ("shipment_status", "status", "order_status", "fulfillment_status")).lower()
    if "rto" in raw or "return" in raw:
        state = "rto"
    elif "deliver" in raw and "undeliver" not in raw and "out for" not in raw:
        state = "delivered"
    elif "cancel" in raw:
        state = "cancelled"
    elif awb or "ship" in raw or "transit" in raw or "dispatch" in raw:
        state = "shipped"
    else:
        state = "processing"
    return state, courier, awb, url
