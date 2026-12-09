# What to do when the bot alerts you

Most fixes need one command on the server. Connect to the server first (Oracle Cloud console → your instance → **Cloud Shell**, or SSH), then:
```bash
cd ~/akshay007bot/dropship/infra
```

| Alert | What it means | Fix |
|---|---|---|
| 🚨 Website problem | Shop not loading | `sudo docker compose ps` then `sudo docker compose up -d`. Still down? `sudo reboot` (everything starts again automatically). |
| 🚨 Automation (n8n) problem / scheduler stopped | Orders are not being checked | `sudo docker compose restart n8n` |
| 🚨 Store order API problem | Bot can't read orders | `sudo docker compose restart wordpress ops` |
| 🚨 Payment gateway problem | Razorpay switched off | WordPress admin → WooCommerce → Settings → Payments → enable Razorpay. Check your Razorpay dashboard for account notices. |
| 🚨 Order #N: payment not verified | Marked paid without a Razorpay reference | Open Razorpay → Payments and search the order. If there's no payment, cancel the order. It was not sent to the supplier. |
| ⚠️ Backups problem | No backup in 30 h | `sudo ./backup.sh` and read the error |
| ⚠️ Disk space | Under 10% free | `sudo docker system prune -f` |
| 🚨 Supplier not connected | Qikink keys missing | Add `QIKINK_CLIENT_ID` / `QIKINK_CLIENT_SECRET` to `.env`, `sudo docker compose up -d`. Waiting orders go out by themselves. |
| 🚨 Qikink wallet needs a top-up | Not enough balance | Top up in Qikink → Wallet yourself. The bot retries every 5 min. |
| 🟡 Supplier order failed | Qikink refused or was down 5 times | Read the error in `/shipping`. Fix (often a missing `qikink_sku` in `config/products.json` or a bad address) and tap **Try again**. |
| 🟡 Order needs a look before shipping | Bad address, duplicate buyer, high value or daily limit | Check the order; call the customer if needed. **Send** or **Cancel**. |
| 🚨 Payment check failed | Razorpay says not captured or wrong amount | Do not ship. Check Razorpay → Payments. |
| ⚠️ Not shipped / not delivered in time | Delay at Qikink or the courier | Ask Qikink support with the order number from `/shipping`. |
| ⚠️ RTO | Parcel returning | Contact the customer; log the charge `/expense 60 rto #1023`. |
| 🟡 Cancelled after it went to Qikink | Customer cancelled/refunded | Cancel it in Qikink → Orders if not printed yet, then tap **Done**. |
| ⚠️ Someone else tried to use your bot | A stranger messaged it | Ignored automatically. Never share the bot token. |
| 🚨 Automation failed: <name> | An n8n workflow errored | `sudo docker compose logs --tail 50 ops n8n`, then send me the output |

## Restore from backup
```bash
sudo docker compose stop wordpress ops n8n
gunzip -c backups/db-YYYYMMDD-HHMM.sql.gz | sudo docker compose exec -T db mariadb -uroot -p"$(sudo grep DB_ROOT_PASSWORD .env | cut -d= -f2)" wordpress
sudo docker compose up -d
```

## Update everything (monthly)
```bash
git pull && sudo docker compose pull && sudo docker compose up -d --build
```
