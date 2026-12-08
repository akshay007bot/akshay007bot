# Rasoiware: automated India dropshipping business

**Start here.** Everything for the business lives in this folder.

| What | Where |
|---|---|
| Your next action (one step at a time) | [docs/STEP-BY-STEP.md](docs/STEP-BY-STEP.md) |
| What's done, tested, or waiting | [docs/CHECKLIST.md](docs/CHECKLIST.md) |
| Products, suppliers, real prices & margins | [research/PRODUCT-RESEARCH.md](research/PRODUCT-RESEARCH.md) |
| Brand: name checks, colours, fonts, voice | [brand/BRAND.md](brand/BRAND.md) |
| Marketing plan, Reel scripts, ad copy | [marketing/MARKETING-PLAN.md](marketing/MARKETING-PLAN.md) |
| Email to the supplier (send after approval) | [docs/SUPPLIER-EMAIL.md](docs/SUPPLIER-EMAIL.md) |
| What to do when an alert arrives | [docs/RUNBOOK.md](docs/RUNBOOK.md) |

## How it works
```
Customer → rasoiware.in (WooCommerce, Razorpay) ──┐
                                                  │ every 5 min
n8n (scheduler) ──► ops bot ──► Telegram (only you) ◄── your taps & commands
                       │
                       └─► DeoDap (live stock & price, every 6 h)
You: place the supplier order when the bot asks (2 min), tap "Placed", send /track.
```
Everything runs on one free Oracle Cloud server in Docker, so your laptop can be off.

## Money so far: ₹0
| Item | Cost | Status |
|---|---|---|
| Server (Oracle Always Free) | ₹0 | needs your sign-up |
| Software (WordPress, WooCommerce, n8n, bot) | ₹0 | open source |
| Domain rasoiware.in | ~₹100–900/yr | 💰 needs approval |
| Razorpay | 2.36% per sale | no monthly fee |
| Email (Brevo free) | ₹0 | 300 emails/day |
| Samples (optional) | ~₹700 | 💰 needs approval |

## For developers
- `ops/`: Python bot and automation service (standard library only). Tests: `cd ops && python3 -m unittest discover -s tests -t .`
- `infra/`: docker-compose, Caddy, `install.sh`, `backup.sh`. `n8n/`: workflows (regenerate with `build_workflows.py`). `store/`: WordPress setup (wp-cli + PHP), pages, products, CSS.
- Secrets are only in `infra/.env` and `infra/config/*.env` on the server, and are git-ignored. **This GitHub repository is public**, so never commit them.
