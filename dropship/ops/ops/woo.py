"""WooCommerce REST API client (read orders, update status/notes/stock).

It never creates refunds or charges: those stay manual by design.
"""
from . import http


class Woo:
    def __init__(self, cfg):
        self.cfg = cfg

    @property
    def enabled(self):
        if not self.cfg.woo_key:  # key file appears after the store is set up: pick it up then
            from .config import _env, _read_env_file
            kv = _read_env_file(_env("WOO_KEYS_FILE", "/config/woo-keys.env"))
            self.cfg.woo_key = kv.get("WOO_CONSUMER_KEY", "")
            self.cfg.woo_secret = kv.get("WOO_CONSUMER_SECRET", "")
        return bool(self.cfg.woo_key and self.cfg.woo_secret)

    def _call(self, method, path, params=None, body=None):
        p = {"consumer_key": self.cfg.woo_key, "consumer_secret": self.cfg.woo_secret}
        p.update(params or {})
        # Inside Docker we talk plain HTTP to the WordPress container; this header
        # tells WordPress the original request was HTTPS (Caddy terminates TLS).
        _, r = http.request(method, f"{self.cfg.woo_url}/wp-json/wc/v3/{path}", params=p,
                            body=body, headers={"X-Forwarded-Proto": "https"}, timeout=30)
        return r

    def orders_modified_since(self, iso_after):
        out, page = [], 1
        while True:
            batch = self._call("GET", "orders", {"modified_after": iso_after, "per_page": 50,
                                                 "page": page, "orderby": "modified",
                                                 "order": "asc", "dates_are_gmt": "true"})
            out.extend(batch)
            if len(batch) < 50:
                return out
            page += 1

    def order(self, woo_id):
        return self._call("GET", f"orders/{woo_id}")

    def set_status(self, woo_id, status):
        return self._call("PUT", f"orders/{woo_id}", body={"status": status})

    def add_note(self, woo_id, note, customer=False):
        return self._call("POST", f"orders/{woo_id}/notes",
                          body={"note": note, "customer_note": customer})

    def set_stock(self, product_id, in_stock):
        return self._call("PUT", f"products/{product_id}",
                          body={"stock_status": "instock" if in_stock else "outofstock"})

    def product(self, product_id):
        return self._call("GET", f"products/{product_id}")
