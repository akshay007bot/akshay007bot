# Product analysis: which print-on-demand products to sell (8 Dec 2026)

**Question:** of everything Qikink can print, which products have the most proven demand in India *and* leave a real profit?

## Method (all live data, nothing invented)
1. **Costs:** Qikink's own product pages (qikink.com/custom/collections/…), card prices on 8 Dec 2026. Drinkware/posters include printing; **apparel, caps and totes do not** (Qikink doesn't publish the print charge, so their profit below is *before* printing).
2. **Demand:** Amazon.in search results (first page, ~70–90 listings each). Two signals: the "X+ bought in past month" badges (summed) and the ratings of the top 10 listings. Raw data: `amazon_demand_2026-12-08.jsonl`.
3. **Profit per order** = selling price − Qikink cost − ₹17.70 box − shipping (₹50 per 500 g) − 2.36% Razorpay, priced at about the Amazon median so we're not the expensive option.

Limits: badges are Amazon's rounded minimums and include non-printed look-alikes; one page of results is a sample, not the whole market. It shows *where demand is*, not a sales forecast.

## Step 1: categories
| Category | Bought/month (badges) | Amazon median ₹ | Qikink cost ₹ | Profit at median ₹ | Verdict |
|---|---|---|---|---|---|
| Steel water bottle | 27,450 | 560 | 295 | ~133–183 (weight) | Demand ✅, weight risk |
| Acrylic poster | 17,850 | 549 | 189 (smallest size) | ~279 | Generic demand; themed searches weak (motivational 2,200, aesthetic 550) → 2nd wave |
| Coffee mug (white) | 10,700 | 249 | 121 | ~54 | Demand ✅, profit ❌ at Amazon price |
| Desk mat | 9,950 | 373 | 236 | ~60 | Profit ❌ |
| Sipper bottle | 8,600 | 755 | 295 | ~370 | ✅ |
| Tumbler | 8,000 | 899 | 519 | ~240 | ✅ |
| Cap | 7,450 | 376 | 210 + print | ~95 − print | Profit ❌ |
| Fridge magnet | 4,650 | 189 | 83 | ~34 | Profit ❌ |
| Hoodie | 3,850 | 879 | 483 + print | ~257 − print | Seasonal (winter); print cost unknown → 2nd wave |
| Planner A5 | 3,650 | 350 | 283 | negative | ❌ |
| Tote bag | 3,550 | 349 | 158 + print | ~115 − print | ❌ |
| Sweatshirt | 3,250 | 619 | 410 + print | ~77 − print | ❌ |
| T-shirt (women / men) | 2,300 / 900 | 449 / 496 | 168 / 200 + print | ~200 − print | Crowded, sizes → returns ❌ |
| Coasters | 1,600 | 299 | 65 | — | Low demand ❌ |
| Magic mug | 1,150 | 289 | 210 | ~6 | ❌ |
| Canvas | 800 | 1,609 | 263 + print | — | Low demand ❌ |

## Step 2: themes inside the strong categories
| Search | Bought/month | Median ₹ | What it tells us |
|---|---|---|---|
| gym motivational steel bottle | **37,250** | 393 | Motivation/hydration bottles are the biggest theme |
| aesthetic sipper bottle | **25,450** | 899 | Sippers sell at high prices |
| couple coffee mug | **19,400** | 599 | Gift sets: high price, high demand |
| chai mug | 17,300 | 331 | Chai theme is real (includes plain glasses) |
| aesthetic tumbler with straw | 14,650 | 949 | Tumblers sell at ₹900+ |
| water bottle time marker | 13,600 | 359 | Time-marker designs are a proven format |
| enamel mug | 5,100 | 451 | Smaller but steady |
| black printed mug | 4,800 | 299 | — |
| funny coffee mug gift | 4,200 | 249 | Cheap, crowded |
| motivational acrylic poster | 2,200 | 345 | weak |
| aesthetic acrylic poster | 550 | 279 | weak |

## Result: the 4 products we sell (only the strongest)
| Product | Why it's in | Price ₹ | Profit/order ₹ (before ads) |
|---|---|---|---|
| **Pani Pi Lo – Time-Marker Sipper 750 ml** | Two of the biggest themes in one (hydration/motivation 37k + time-marker 13.6k), on the best-margin blank (light aluminium sipper, median ₹755–899) | 599 (below median) | **222** |
| **Iced Chai Era – Steel Tumbler** | Tumblers 8k–14.6k/month at ₹900+ | 899 (≈ median) | **241** |
| **Adrak & Elaichi – Couple Mug Set** | Couple mugs 19.4k/month, median ₹599; gift purchase (Valentine's Day 14 Feb is 9 weeks away) | 599 (= median) | **151** |
| **Cutting Chai Club – Enamel Mug** | Enamel 5.1k + chai theme 17.3k; distinctive, little direct competition | 449 (≈ median) | **140** |

**Dropped:** the ceramic "Adrak · Elaichi · Masala" single mug (cheap ₹200–250 competition, thin profit) and the steel "Pani Pi Lo" bottle (same design works better on the lighter, higher-priced sipper).

**Second wave (only after the first 4 sell):** acrylic posters (check sizes/costs), winter hoodies (once Qikink confirms the print charge).

## Honest risk
These categories sell well on Amazon, but **our designs and our brand are untested**. Expect most sales to come from Reels, gifting and word of mouth, not search. Rule: any product with no sales after 4 weeks of posting is replaced. Because it's print-on-demand, an unsold product costs ₹0.

## To confirm with Qikink before launch
Sipper and tumbler packed weights (shipping slab), tumbler lid/straw type, mug capacity, blank country of origin.
