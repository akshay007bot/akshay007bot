"""Supplier catalogue reader.

DeoDap runs a public Shopify storefront; /products/<handle>.js returns live price
(in paise) and availability. There is NO official ordering API, so ordering stays
a human step that the bot prepares and you confirm.
"""
import json

from . import http


def load_products(path):
    """products.json maps each store product to its supplier listing."""
    try:
        with open(path) as f:
            return json.load(f)["products"]
    except FileNotFoundError:
        return []


def deodap_status(handle, base="https://deodap.in"):
    _, d = http.request("GET", f"{base}/products/{handle}.js",
                        headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    return {"available": bool(d.get("available")), "price": d["price"] / 100.0,
            "title": d.get("title", ""), "url": f"{base}/products/{handle}"}
