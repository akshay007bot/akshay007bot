# Implementation checklist

Legend: ✅ done & tested here · 🧪 built & tested with stand-ins (needs your accounts to test for real) · ⏳ waiting on you · ❌ not possible within budget (with the closest safe alternative)

## Automatic order flow (top priority)
Supplier: **Qikink** (only supplier found with a working ordering API, see `research/PRODUCT-RESEARCH.md`).

| # | Step | How | Evidence |
|---|---|---|---|
| 1 | Receive order | n8n every 5 min → ops reads WooCommerce orders | ✅ tested with real WooCommerce (earlier run) |
| 2 | Verify payment | Must have a Razorpay payment id; optional direct Razorpay check: captured, INR, exact amount | ✅ unit tests `unverified_payment`, `razorpay_amount_mismatch` · ⏳ Razorpay test mode |
| 3 | Check stock | Print-on-demand: no stock to run out of. Qikink "blank out of stock" comes back as an order error → alert | 🧪 |
| 4 | Validate customer | Name, address, city, state, 6-digit PIN, Indian mobile, India only | ✅ `bad_address_held_for_approval_then_sent` |
| 5 | Duplicate check | Same phone twice in 24 h → held for you; same order never sent twice (key `RW<order no>`, lookup before every create) | ✅ `duplicate_buyer…`, `goes_to_qikink_exactly_once`, `crash_after_send_never_creates_twice` |
| 6 | Fraud / risk | High value (≥₹2,500), >5 items, disposable email, daily supplier spend limit (₹2,000) | ✅ `…spend_limit_are_flagged` |
| 7 | Place supplier order | Qikink API `POST /api/order/create`, automatic for clean prepaid orders | 🧪 fake Qikink server; ✅ real sandbox reached and wrong keys correctly refused (8 Dec 2026) · ⏳ your sandbox keys |
| 8 | Store supplier reference | Saved in the bot's database + private WooCommerce note | 🧪 |
| 9 | Fulfilment status | Every 30 min `GET /api/order` | 🧪 · ⏳ confirm field names with Qikink |
| 10 | Tracking | First AWB seen → customer email with courier + AWB, order completed | 🧪 `tracking_reaches_customer…` (no duplicate emails) |
| 11 | Update store | Status + notes via WooCommerce API | ✅ |
| 12 | Notify customer | WooCommerce emails (order received, processing, shipped with tracking, refunded) | ⏳ needs Brevo SMTP (Step 8); without it no email arrives (found in testing) |
| 13 | Costs & profit | Product + ₹50 shipping + ₹40.12 COD fee + 2.36% gateway + GST (when registered) + ads/RTO expenses | ✅ `profit_separates…` |

Failure handling, all tested with the fake server:
- Qikink down → retried every 5 min, up to 5 tries, then 🟡 "Try again / Give up" ✅ `supplier_outage…`, `supplier_recovers…`
- Wallet empty → 🚨 "top up the wallet yourself", retries automatically after ✅ `empty_wallet…`
- Token expired → logs in again by itself ✅ `expired_token…`
- Keys missing → orders wait, then go out automatically once keys are added ✅ `not_connected…`
- Not shipped after 4 days / not delivered after 9 days → ⚠️ ✅ `late_shipment…`
- RTO → ⚠️ and log the charge with `/expense` ✅
- Cancelled/refunded after sending → 🟡 "cancel it in the Qikink dashboard" ✅ `cancel_after_sent…`
- **COD:** off at launch. If you enable it: address checks + you confirm with the customer by phone → ✅ `cod_needs_confirmation…`
  ❌ automatic customer confirmation (SMS/WhatsApp OTP) needs a paid SMS/WhatsApp API. Closest free option: your one-tap approval after a call.
- ❌ cancelling at Qikink through the API: not documented. Alternative: the bot tells you and you cancel in the dashboard (asked Qikink, `SUPPLIER-EMAIL.md`).

## Infrastructure
- 🧪 Docker stack: WordPress + WooCommerce, MariaDB, n8n, ops bot, Caddy (automatic HTTPS). Full stack ran locally on 8 Dec 2026.
- 🧪 Only ports 80/443 open; n8n behind a password + its own login; bot API not reachable from the internet; SSH keys only; fail2ban; automatic security updates.
- 🧪 Nightly backups (database, shop files, n8n, bot data), 14-day retention, optional off-site copy. A backup ran and the archives were checked.
- ⏳ Oracle server (Step 3). ⏳ Domain (Step 5, 💰).

## Telegram command centre
- 🧪 /start /help /status /orders /shipping /alerts /profit /inventory /expense /track /pending
- ✅ Only your Telegram id is obeyed; strangers ignored and reported once a day.
- ✅ Buttons only record decisions or retry a supplier order. **No code pays, refunds, or tops up anything.**
- ✅ Successful orders are silent. Alerts only for problems, approvals and the daily report.
- ✅ Double-tapping a button does nothing the second time.

## Automation (n8n)
| # | Workflow | Status |
|---|---|---|
| 00 | Error handler → 🚨 Telegram | 🧪 a broken workflow produced exactly one alert |
| 01 | Orders: payment check, risk checks, **automatic Qikink order**, retries, COD, cancellations (5 min) | 🧪 |
| 02 | Products/prices (6 h) | 🧪 |
| 03 | Health: website, n8n, order API, payment gateway, **Qikink API**, backups, disk, email (5 min) | 🧪 |
| 04 | Daily report 9 PM | ✅ |
| 05 | Weekly content drafts (never posted) | 🧪 |
| 06 | **Shipping: status, tracking email, delays, RTO (30 min)** | 🧪 |

Every workflow reports failures to Telegram; every job is safe to run twice (unique keys); one job runs at a time.
Of the 16 requested workflows, these share the 7 schedules above: support (FAQ/Track/Contact pages; ❌ no AI inbox, needs a paid email/WhatsApp API), refunds (approval reminders; refunds are always done by you), backups (server cron 02:30), recovery (retries + watchdog).

## Store
- 🧪 Mobile-first Storefront theme, home page, About, Contact + Grievance Officer, Shipping, Returns (made-to-order rule), Privacy (DPDP), Terms, FAQ, Track order.
- 🧪 India-only, INR, free shipping, COD off, Razorpay installed but **off**, **"coming soon"** mode, only verified buyers can review.
- ✅ 4 products chosen by data (`research/PRODUCT-ANALYSIS.md`), 5 original print files (`brand/designs/`), products saved as **drafts**.
- ✅ Product sets (couple mugs = 2 Qikink items in one order) and per-product shipping weights. Unit test `couple_set_becomes_two_qikink_items`.
- ⏳ Mock-up photos from Qikink (Step 7). ⏳ Legal name/address. ⏳ CA advice on GST (`LEGAL-GST.md`). ⏳ Confirm blank origin/weight with Qikink.

## Payments: see `PAYMENTS.md` (Razorpay chosen, test plan ready) ⏳ KYC + test mode.
## Marketing: drafts only, nothing posted or paid without you (`marketing/MARKETING-PLAN.md`).
## Finance: `/profit` shows revenue, refunds, product + shipping (incl. COD fee), GST (once registered), gross margin, gateway fees, expenses (ads, RTO…), net profit and estimated cash.

## Test log
| Date | What | Result |
|---|---|---|
| 8 Dec 2026 | 25 automated tests (`cd ops && python3 -m unittest discover -s tests -t .`) incl. a fake Qikink HTTP server | 25/25 pass |
| 8 Dec 2026 | Real Qikink sandbox, wrong keys | 401 "Invalid client_id or client_secret" handled: clear message, not retried forever |
| 8 Dec 2026 | Earlier full-stack run (WooCommerce, n8n, bot, backups) | passed (DeoDap version; order flow since replaced) |
| ⏳ | Qikink sandbox order with your keys | |
| ⏳ | Razorpay test-mode payments | |
| ⏳ | Real email delivery via Brevo | |
| ⏳ | Server restart / workflow recovery on Oracle | |
