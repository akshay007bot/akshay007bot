# Implementation checklist

Legend: ✅ done & tested · 🧪 built & tested in a local copy (needs your server/accounts to go live) · ⏳ waiting on you · ❌ not possible / not automated (with the safe alternative)

## Infrastructure
- 🧪 Docker stack: WordPress + WooCommerce, MariaDB, n8n, ops bot, Caddy (automatic HTTPS). Full stack ran locally on 8 Dec 2026.
- 🧪 Only ports 80/443 open; n8n behind a password + its own login; bot API not reachable from the internet; SSH keys only; fail2ban; automatic security updates.
- 🧪 Nightly backups (database, shop files, n8n, bot data), 14-day retention, optional off-site copy. Backup ran and archives were checked.
- ⏳ Oracle Always Free server (Step 2). ⏳ Domain (Step 4, 💰 approval).

## Telegram command centre
- 🧪 /start /help /status /orders /alerts /profit /inventory, plus /expense /track /pending. Tested against a simulated Telegram API.
- ✅ Only your Telegram id is obeyed (unit test). Strangers are ignored and reported once a day.
- ✅ Buttons only record decisions. **There is no code that pays, refunds or spends** (unit test checks refund approval never refunds).
- ✅ Double-tapping a button does nothing the second time.
- ⏳ Real bot token (Step 1).

## Automation (n8n, 6 workflows)
| # | Workflow | Status |
|---|---|---|
| 00 | Error handler → 🚨 Telegram | 🧪 a deliberately broken workflow produced exactly one alert |
| 01 | New orders, payment check, COD approval, supplier-order request, cancellations (5 min) | 🧪 tested with real WooCommerce orders |
| 02 | Supplier stock & price sync, auto-hide out-of-stock (6 h) | 🧪 live DeoDap data |
| 03 | Health: website, n8n, order API, payment gateway, backups, disk, email (5 min) | 🧪 caught a real n8n crash during testing |
| 04 | Daily report 9 PM | ✅ unit-tested |
| 05 | Weekly content drafts (never posted) | 🧪 |

Requested items and how each is covered:
1. Product research & supplier monitoring: `research/scan_supplier.py` plus the 6-hourly stock/price check.
2. Supplier enquiry tracking: draft ready (`docs/SUPPLIER-EMAIL.md`). ⏳ no email inbox connected, so tracking replies is manual.
3. Inventory sync: ✅
4. New order detection: ✅ 5. Payment verification: ✅ (blocks shipping without a Razorpay reference) 6. COD handling: ✅ (COD off; if enabled, every COD order needs your approval)
7. Supplier order forwarding: ❌ **DeoDap has no ordering API.** Safe alternative: the bot sends you the exact products, link and address, and you place the order on DeoDap (about 2 min). You tap "Placed" and it records it.
8. Shipping & tracking: ✅ `/track` emails the customer and completes the order.
9. Customer notifications: ✅ WooCommerce emails. ⏳ needs free SMTP (Step 6). Without it, emails don't send (found in testing).
10. FAQ support: FAQ, Track-order and Contact pages. ❌ no AI chat (an email inbox or WhatsApp API would be needed).
11. Refund/cancellation escalation: ✅ approvals. Refunds are always done by you in WooCommerce.
12. Daily sales & expense report: ✅
13. Error detection & recovery: ✅ alerts. Containers restart themselves; the runbook covers the rest.
14. Backup & health monitoring: ✅

## Store
- 🧪 Brand look, mobile-first Storefront theme, home page, 3 products (drafts, honest descriptions, country of origin), About, Contact + Grievance Officer, Shipping, Returns, Privacy (DPDP Act), Terms, FAQ, Track order.
- 🧪 India-only, INR, free shipping, COD off, Razorpay installed but **off**, store in **"coming soon"** mode, only verified buyers can review.
- ⏳ Product photos (DeoDap permission or 💰 samples). ⏳ Legal name/address. ⏳ GST check with a CA.

## Marketing
- ✅ Strategy, audiences, 3 Reel scripts, ad copy, 4-week calendar (`marketing/MARKETING-PLAN.md`). Nothing gets published or paid without you.

## Finance
- ✅ `/profit` shows revenue, refunds, product + shipping cost, **gross margin**, payment fees, expenses (ads, RTO, software, samples, domain), **net profit** and estimated cash. Product costs come from live supplier prices, so they're labelled as estimates.
