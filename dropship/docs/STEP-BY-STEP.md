# Your steps, one at a time

Do **one step**, tell me "done", and I'll guide the next. Steps marked 💰 cost money and need your yes first. **Never paste passwords, OTPs, API keys or tokens into chat.** You type them only on the server, in the files named below.

### Step 1: Qikink account (free, ~10 min): this unlocks automatic fulfilment
1. Sign up at https://qikink.com (free; no subscription).
2. Dashboard → **Integration → Custom API** → request API access. Note the **Client ID** and **Client Secret** somewhere private (not in chat). You'll type them on the server in Step 4. We start in **sandbox** (test orders; nothing printed or charged).
3. Send Qikink the questions in [SUPPLIER-EMAIL.md](SUPPLIER-EMAIL.md) and paste their reply to me.

### Step 2: Telegram bot (free, 3 min)
1. In Telegram, search **@BotFather** (blue tick) → **Start** → `/newbot`. Name: `Rasoiware Ops`; username ending in `bot`.
2. BotFather gives you a **token**. Keep it secret. Don't paste it to me.
3. Search **@userinfobot** → Start. It shows your **Id** (a number).

### Step 3: Oracle Cloud free server (free, ~15 min; card for identity check only)
1. https://signup.oraclecloud.com, home region **India South (Hyderabad)** (cannot be changed later).
2. Use a Visa/Mastercard; RuPay cards are often rejected. Oracle places a small temporary hold.
3. **Create a VM instance** → **Ubuntu 24.04** → shape **VM.Standard.A1.Flex** (Always Free) with 2 OCPU / 12 GB → **Save private key** → Create. "Out of capacity"? Try later; don't upgrade to paid.
4. Instance → Subnet → Security List → **Add ingress rules** for ports **80** and **443** from `0.0.0.0/0`.

### Step 4: Install everything (one command, ~10 min)
Open the instance's **Cloud Shell** or SSH, then:
```bash
git clone -b ccr-2bd0eacb-2m4qhz https://github.com/akshay007bot/akshay007bot.git && sudo bash akshay007bot/dropship/infra/install.sh
```
It asks: domain, dashboard address, Telegram token, Telegram id. Then add the Qikink keys:
```bash
cd ~/akshay007bot/dropship/infra && sudo nano .env
```
Fill `QIKINK_CLIENT_ID=` and `QIKINK_CLIENT_SECRET=` (leave `QIKINK_LIVE=0`), save (Ctrl+O, Enter, Ctrl+X), then:
```bash
sudo docker compose up -d
```
Send `/status` to your bot: "Supplier API (Qikink)" should show ✅.

### Step 5 💰: Domain (~₹100–₹900 for year 1, needs your approval)
1. Free trademark check: https://tmrsearch.ipindia.gov.in/estatus → Wordmark → `RASOIWARE`, classes 21 (mugs, bottles) and 35. Send me a screenshot.
2. If clear, buy `rasoiware.in`. Point **A records** for `@`, `www` and `ops` to your server IP.

### Step 6: Build the shop (one command)
```bash
cd ~/akshay007bot/dropship/infra && sudo cp config/business.env.example config/business.env && sudo nano config/business.env
```
Fill in legal name, address, city, support email and grievance officer (you). Leave GSTIN empty for now. Then:
```bash
sudo docker compose run --rm wpcli sh /store/setup-store.sh
```

### Step 7: Products at Qikink (free, ~15 min)
1. In Qikink, create 5 products and upload the matching print file from `brand/designs/` (I'll send you the PNGs): Sipper bottle 750 ml ← `pani-pi-lo-time-marker.png`; White enamel mug ← `cutting-chai-club.png`; Color coffee mug ← `couple-adrak.png`; Color coffee mug ← `couple-elaichi.png`; Tumbler ← `iced-chai-era.png`.
2. Qikink shows mock-up photos. Download them; I add them to the store.
3. Copy each product's **SKU** into `infra/config/products.json` (`qikink_sku`; for the couple set, the two mug SKUs go in `qikink_items`), then `sudo docker compose restart ops`. `/inventory` should show all 4 products linked.

### Step 8: Customer emails (free)
Free **Brevo** account → verify your domain (Brevo shows 3 DNS records: add them at your registrar) → SMTP & API → put login and key in `.env` (`SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`) → `sudo docker compose up -d`. We then send one real test email.

### Step 9: Payments in test mode (free to open)
Razorpay account → KYC (PAN + bank, done by you on Razorpay's site) → **Test mode** keys → WordPress → WooCommerce → Payments → Razorpay. Optional: put the same test keys in `.env` (`RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`) for the bot's extra payment check. We run the test plan in [PAYMENTS.md](PAYMENTS.md) together: success, failure, abandoned, duplicate, refund. Each test order flows into the **Qikink sandbox**.

### Step 10: Legal check
Take [LEGAL-GST.md](LEGAL-GST.md) to a CA (~₹500–₹1,500 one-time) and tell me what they say about GST registration.

### Step 11: Launch approval 💰
1. Qikink: top up the wallet yourself (e.g. ₹1,000; this is your stock money) and ask Qikink to enable the **live** API. Live keys and product SKUs can differ from the sandbox ones: replace them in `.env` and `products.json`.
2. I send you the final checklist. You reply "approve launch". Then we set `QIKINK_LIVE=1`, switch Razorpay to live, publish the 4 products and switch off "coming soon".
