"""Ranks DeoDap products by how many Indian states list them as a bestseller.
A product on 30+ state bestseller lists is selling across the country (a real demand signal).
Usage: python3 scan_supplier.py [--top 60]   (prints a CSV; takes ~1 minute)
"""
import collections, csv, json, sys, time, urllib.request

BASE = "https://deodap.in"
UA = {"User-Agent": "Mozilla/5.0"}
SKIP = ("jewel", "gift", "incense", "agarbatti", "earring", "mangal", "necklace", "pooja", "envelope")

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)

def main(top=60):
    handles = []
    for page in range(1, 6):
        cols = get(f"{BASE}/collections.json?limit=250&page={page}")["collections"]
        if not cols:
            break
        handles += [c["handle"] for c in cols if c["handle"].endswith("best-selling")]
    count, info = collections.Counter(), {}
    for h in handles:
        for p in get(f"{BASE}/collections/{h}/products.json?limit=250")["products"]:
            count[p["handle"]] += 1
            info[p["handle"]] = p
        time.sleep(0.5)
    w = csv.writer(sys.stdout)
    w.writerow(["states_bestseller", "of_states", "type", "supplier_cost_inr", "supplier_mrp_inr", "grams", "origin", "in_stock", "url"])
    n = 0
    for h, c in count.most_common():
        p = info[h]; v = p["variants"][0]
        if any(s in p["product_type"].lower() for s in SKIP):
            continue
        origin = "China" if "China" in p["tags"] else ("India" if {"India", "india"} & set(p["tags"]) else "?")
        w.writerow([c, len(handles), p["product_type"], v["price"], v["compare_at_price"], v["grams"], origin,
                    any(x["available"] for x in p["variants"]), f"{BASE}/products/{h}"])
        n += 1
        if n >= top:
            break

if __name__ == "__main__":
    main(int(sys.argv[2]) if len(sys.argv) > 2 else 60)
