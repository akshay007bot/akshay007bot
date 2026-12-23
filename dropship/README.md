# Rasoiware: automated India print-on-demand store

**Start here.** Everything for the business lives in this folder.

| What | Where |
|---|---|
| Your next action (one step at a time) | [docs/STEP-BY-STEP.md](docs/STEP-BY-STEP.md) |
| What's done, tested, or waiting | [docs/CHECKLIST.md](docs/CHECKLIST.md) |
| Products, suppliers, real prices & margins | [research/PRODUCT-RESEARCH.md](research/PRODUCT-RESEARCH.md) |
| Brand: name checks, colours, fonts, voice | [brand/BRAND.md](brand/BRAND.md) |
| Marketing plan, Reel scripts, ad copy | [marketing/MARKETING-PLAN.md](marketing/MARKETING-PLAN.md) |
| Questions for Qikink | [docs/SUPPLIER-EMAIL.md](docs/SUPPLIER-EMAIL.md) |
| Payments: Razorpay vs Cashfree, test plan | [docs/PAYMENTS.md](docs/PAYMENTS.md) |
| GST & legal: questions for your CA | [docs/LEGAL-GST.md](docs/LEGAL-GST.md) |
| Print files (original designs) | [brand/designs/](brand/designs/) |
| What to do when an alert arrives | [docs/RUNBOOK.md](docs/RUNBOOK.md) |

## How it works
```
Customer pays on rasoiware.in (WooCommerce + Razorpay)
   │ every 5 min
n8n ──► ops bot: payment verified? address valid? duplicate? risk? spend limit?
            │ all clear                         │ anything odd
            ▼                                   ▼
      Qikink API: order placed            Telegram: you tap Send / Cancel
      (prints, packs, ships in 2–3 days)
            │ every 30 min
            ▼
      AWB found → customer gets tracking email, order completed
      delay / RTO / failure → Telegram alert
```
You don't place supplier orders. You only see problems, approvals and a daily report.
Everything runs on one free Oracle Cloud server in Docker, so your laptop can be off.

## Money so far: ₹0
| Item | Cost | Status |
|---|---|---|
| Server (Oracle Always Free) | ₹0 | needs your sign-up |
| Software (WordPress, WooCommerce, n8n, bot) | ₹0 | open source |
| Domain rasoiware.in | ~₹100–900/yr | 💰 needs approval |
| Razorpay | 2.36% per sale | no monthly fee |
| Email (Brevo free) | ₹0 | 300 emails/day |
| Qikink | ₹0/month; you pay per order from a prepaid wallet | wallet top-up is your money for stock |
| Samples (optional, for real photos) | ~₹250–400 each | 💰 needs approval |

## For developers
- `ops/`: Python bot and automation service (standard library only). Tests: `cd ops && python3 -m unittest discover -s tests -t .`
- `infra/`: docker-compose, Caddy, `install.sh`, `backup.sh`. `n8n/`: workflows (regenerate with `build_workflows.py`). `store/`: WordPress setup (wp-cli + PHP), pages, products, CSS.
- Secrets are only in `infra/.env` and `infra/config/*.env` on the server, and are git-ignored. **This GitHub repository is public**, so never commit them.
