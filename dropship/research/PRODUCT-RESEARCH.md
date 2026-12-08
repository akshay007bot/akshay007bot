# Product & supplier research

## Update 8 Dec 2026: why we moved from DeoDap to Qikink (automatic fulfilment)
Your new top rule is "no manual supplier order placement". I checked each candidate supplier for a real ordering API or store integration. Results from their own websites:

| Supplier | Automatic orders? | Verdict | Evidence |
|---|---|---|---|
| DeoDap | ❌ No API, no dropship program (its dropship pages return 404). All products tagged no-COD. | Rejected | deodap.in pages, Shopify product tags |
| Roposo Clout | — | Rejected: service discontinued (April 2026) | Roposo announcement |
| DropSetu | — | Rejected: waitlist, not yet operating | dropsetu site |
| UNICSI | Shopify app; WooCommerce not confirmed; needs Shopify (over budget) | Not chosen until they confirm WooCommerce + costs in writing | unicsi site |
| CJ Dropshipping | Has API, but ships from China (2–3 weeks) | Not suitable for India-fast delivery | — |
| **Qikink** | ✅ Official REST API (order create, order lookup) and an official WooCommerce plugin (v1.1.2, 1,000+ installs) | **Chosen** | sandbox.qikink.com answered our API calls on 8 Dec 2026; wordpress.org plugin page; qikink.com pricing pages |

Qikink is print-on-demand: nothing is bought upfront, each item is printed after an order, shipped in your brand name from India. Facts from qikink.com (8 Dec 2026): processing 2–3 days, delivery 2–5 days; shipping ₹50 per 500 g (surface), COD charge ₹40.12 per order; box packing ₹17.70; damage claims within 7 days with unboxing video; RTO parcels kept 100 days, reship handling ₹20 + GST; COD money remitted in about 4–7 days; costs are deducted from a prepaid wallet.

**How orders reach Qikink:** our bot calls Qikink's API after payment and risk checks. We do *not* also install Qikink's WooCommerce plugin: two paths could ship the same order twice. One path = one source of truth.

## The new range: original chai-culture designs (no copied art)
| Product (Qikink blank) | Qikink price ₹ (+₹17.70 box) | Our price ₹ | Amazon.in median for similar ₹ | Profit/order before ads ₹* |
|---|---|---|---|---|
| Cutting Chai Club – Enamel mug | 231 → 248.70 | 499 | 399 (printed enamel mugs) | 188 |
| Adrak · Elaichi · Masala – Colour mug | 158 → 175.70 | 399 | 220 (chai quote mugs) | 164 |
| Pani Pi Lo – Steel bottle 750 ml | 295 → 312.70 | 599 | 395 (printed 750 ml steel bottles) | 222 (172 if it ships in the 1 kg slab) |

\* our price − Qikink cost − ₹50 shipping − 2.36% Razorpay fee. Amazon medians from amazon.in search results on 8 Dec 2026 (sample of ~75 listings each).

Honest view: our prices are **above** the Amazon median. That is normal for original-design brands, but it means sales depend on the designs and Reels, not on price. Start with these 3, watch `/profit`, and drop any design that doesn't sell in 4 weeks.

**Still to verify before launch** (they affect cost and labels): blank country of origin, packed weight of the bottle, exact capacities. Questions are in `docs/SUPPLIER-EMAIL.md`.

---

## Earlier research (DeoDap, kept for reference)

## How I researched (all live data, nothing invented)
1. **Supplier:** DeoDap (deodap.in), an Indian wholesaler shipping from Gujarat. Its public catalogue gave real prices for ~2,500 products.
2. **Demand signal:** DeoDap publishes a "best-selling" list for each of 38 Indian states/UTs. I counted how many state lists each product appears on. A product on 30+ lists is selling across the country. Re-run any time: `python3 research/scan_supplier.py` (output: `deodap_bestsellers_2026-12-08.csv`).
3. **Competition:** prices of the same item type on Amazon.in search results (median, and the cheapest offer seen).
4. **Shipping:** I asked DeoDap's checkout for a shipping quote (no order placed) for Bengaluru 560001 and Delhi 110001. Result: **₹49 standard (6–8 days) or ₹99 fast**, flat, for every item tested.
5. **Fees:** Razorpay 2% + 18% GST = **2.36%** (Razorpay's published standard rate; no setup fee).

## Niche chosen: compact kitchen gadgets
- Kitchen items fill DeoDap's national bestseller lists (bag sealer 34/38 states, blender 32/38).
- No sizes, so fewer "doesn't fit" returns than clothes or shoes (clothes and shoes have the highest return rates in India).
- Visual "watch it work" products are ideal for faceless Reels.
- Light parcels (80–450 g) keep shipping at the ₹49 minimum.

## 10 candidates (profit = our price − supplier cost − ₹49 shipping − 2.36% fee; **before advertising**)

| # | Product | DeoDap cost ₹ | Our price ₹ | Amazon.in median ₹ | State bestseller lists (of 38) | Origin | Profit/order before ads ₹ | Gross % | Main risk |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Portable USB blender 380 ml | 226 | 799 | 899 (low 325) | 32 | China | 505 | 63% | Electronic: defect risk |
| 2 | Mini bag sealer | 98 | 299 | 329 (low 139) | 34 | China | 145 | 48% | Low price = thin profit after ads |
| 3 | Oil spray bottle 300 ml | 122 | 299 | 249 (low 99) | 26 | China | 121 | 40% | Amazon cheaper |
| 4 | Kitchen faucet sprayer | 194 | 349 | 299 (low 209) | 30 | China | 98 | 28% | Fit issues with taps → returns |
| 5 | Thumb-press spice grinder | 198 | 399 | 399 (low 265) | 22 | China | 143 | 36% | Margin thin |
| 6 | Electric mini garlic chopper 250 ml | 223 | 549 | 569 (low 449) | 8 | China | 264 | 48% | Electronic: defect risk |
| 7 | Steel chopping board (large) | 177 | 549 | 569 (low 379) | 19 | India | 310 | 56% | Heavier parcel (450 g) |
| 8 | Telescopic microfiber duster | 95 | 299 | 299 (low 199) | 32 | China | 148 | 49% | Bulky, low value |
| 9 | Handheld milk frother | 169 | 299 | 301 (low 99) | 8 | China | 74 | 25% | Amazon much cheaper |
| 10 | Honeycomb ice tray (3) | 92 | 199 | 169 (low 125) | 8 | ? | 53 | 27% | Margin too thin |

## Shortlist (top 3)

### 1. Portable USB blender 380 ml: hero product
- **Supplier:** DeoDap, https://deodap.in/products/portable-usb-electric-juicer-blender-mixer-protein-shaker-380ml (brand on product: Chef's Embrace)
- **Verified cost:** ₹226 · **Shipping:** ₹49 · **Our price:** ₹799 · **Profit before ads:** ~₹505 (63%)
- **Demand evidence:** on 32 of 38 state bestseller lists; Amazon median ₹899 across 43 listings.
- **Risks:** battery/motor defects (DeoDap only accepts claims within 48 h with an unboxing video); cheaper no-name versions on Amazon (₹325+).
- **Integration:** live stock and price readable automatically. **Ordering is manual** (no API).

### 2. Stainless-steel chopping board (large): safe, Made in India
- **Supplier:** https://deodap.in/products/large-stainless-steel-chopping-cutting-board-1-pc
- **Verified cost:** ₹177 · **Shipping:** ₹49 · **Our price:** ₹549 · **Profit before ads:** ~₹310 (56%)
- **Demand evidence:** 19/38 state lists; Amazon median ₹569 (79 listings).
- **Risks:** low (no electronics, nothing to break). Heavier parcel. Shows scratches over time.

### 3. Electric mini chopper 250 ml: the daily-use upsell
- **Supplier:** https://deodap.in/products/2374-electric-mini-garlic-chopper-250ml-3 (brand on product: Quickslice)
- **Verified cost:** ₹223 · **Shipping:** ₹49 · **Our price:** ₹549 · **Profit before ads:** ~₹264 (48%)
- **Demand evidence:** 8/38 state lists (weaker); Amazon median ₹569 (45 listings), so customers already pay this price.
- **Risks:** electronic, so some units may be faulty. Weaker demand signal, so test it last.

**Bundle idea:** "Prep Kit" (blender + chopper) for ₹1,199: one ₹49 shipment, ~₹675 profit before ads.

## Honest warnings
- **Ad cost decides profit.** If one sale costs ₹300 in Instagram ads, the blender still makes ~₹200 but the ₹299 items lose money. So we start with the blender and organic (free) Reels, and only spend on ads after you approve.
- **Prepaid only at launch.** DeoDap does not offer COD. On a refused parcel they keep 2× shipping + 10%. If we offered COD, every refused parcel would cost us money and we would have paid the supplier upfront. Many Indian shoppers prefer COD, so expect fewer orders. We can add "partial COD" later.
- **Parcels will show DeoDap / manufacturer branding** unless DeoDap confirms blind shipping. See the supplier email draft in `docs/SUPPLIER-EMAIL.md`.
- **Product photos:** not copied yet. We need DeoDap's permission to use their photos, or you buy one sample of each (₹226 + ₹177 + ₹223 + shipping ≈ ₹700, **needs your approval**) and we shoot our own.

## Re-verify before launch
Prices change. The bot checks DeoDap stock and prices every 6 hours. If a price moves by 5% or more, it asks you on Telegram before anything changes.
