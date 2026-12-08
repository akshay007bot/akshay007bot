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
| 🚨 Order #N: payment not verified | Marked paid without a Razorpay reference | Open Razorpay → Payments and search the order. If there's no payment, cancel the order. **Do not ship.** |
| ⚠️ Backups problem | No backup in 30 h | `sudo ./backup.sh` and read the error |
| ⚠️ Disk space | Under 10% free | `sudo docker system prune -f` |
| ⚠️ Out of stock at supplier | Product hidden automatically | Nothing to do. It comes back when DeoDap restocks. |
| 🟡 Supplier price changed | Your profit changed | Tap Keep or Pause. Then update `supplier_cost_inr` in `config/products.json`. |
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
