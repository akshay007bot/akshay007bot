# Your steps, one at a time

Do **one step**, tell me "done", and I'll guide the next. Each one takes 5–15 minutes. Steps marked 💰 cost money and need your yes first.

### Step 1: Create your Telegram bot (free, 3 min)
1. In Telegram, search **@BotFather** (blue tick) → tap **Start** → send `/newbot`.
2. Name: `Rasoiware Ops`. Username: something ending in `bot`, e.g. `rasoiware_ops_bot`.
3. BotFather replies with a **token** (looks like `123456:ABC...`). **Keep it secret. Don't paste it to me in chat.** You will paste it once, into the server, in Step 3.
4. Search **@userinfobot** → Start. It shows your **Id** (a number). Note it down.

### Step 2: Oracle Cloud free server (free, ~15 min; card needed for identity check only)
1. Go to https://signup.oraclecloud.com, choose home region **India South (Hyderabad)**. Reports say Hyderabad has more free capacity than Mumbai, and you can't change the region later.
2. Card check: Oracle places a small temporary hold. Reports say **RuPay cards are often rejected**; use a Visa/Mastercard debit or credit card.
3. After login: **Create a VM instance** → Image **Ubuntu 24.04** → Shape **Ampere VM.Standard.A1.Flex** (Always Free eligible) with 2 OCPU / 12 GB → **Save private key** → Create.
   - If it says "out of capacity", try again later. Don't upgrade to a paid plan; tell me and we'll pick an alternative.
4. Instance page → Subnet → Security List → **Add ingress rules** for ports **80** and **443** from `0.0.0.0/0`.

Free-tier limits changed in 2026. Oracle's docs say 4 cores/24 GB; news reports say 2 cores/12 GB. This setup fits in 2 cores/12 GB.

### Step 3: Install everything (one command, ~10 min)
Open the instance → **Cloud Shell** or SSH, then paste:
```bash
git clone -b ccr-2bd0eacb-2m4qhz https://github.com/akshay007bot/akshay007bot.git && sudo bash akshay007bot/dropship/infra/install.sh
```
It asks 4 questions: domain, dashboard address, Telegram token, Telegram id. Secrets you type stay only on the server, never in GitHub.

### Step 4 💰: Buy the domain (~₹100–₹900 for year 1, needs your approval)
1. First run the free trademark check: https://tmrsearch.ipindia.gov.in/estatus → Wordmark → `RASOIWARE`, class 21. Send me a screenshot.
2. If it's clear, buy `rasoiware.in` at any registrar. Point an **A record** for `@`, `www` and `ops` to your server's public IP.

### Step 5: Build the shop (one command)
```bash
cd ~/akshay007bot/dropship/infra && sudo cp config/business.env.example config/business.env && sudo nano config/business.env
```
Fill in your legal name, address, city, support email and grievance officer (you). Leave GSTIN empty for now. Then:
```bash
sudo docker compose run --rm wpcli sh /store/setup-store.sh
```

### Step 6: Customer emails (free)
Create a free **Brevo** account → SMTP & API → copy the SMTP login and key into `.env` (`SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`), then `sudo docker compose up -d`.

### Step 7: Payments (free to open, 2.36% per sale)
Razorpay account → KYC with PAN + bank → **Test mode** keys first. Put them in WordPress → WooCommerce → Payments → Razorpay. We do a test purchase together. **Live mode only after you approve.**

### Step 8: Legal check before going public
- **GST:** selling goods from your own website to other states most likely needs GST registration (free at gst.gov.in). I found no turnover exemption for this. Please confirm with a CA (~₹500–₹1,500 one-time) before launch.
- Send the supplier email in `docs/SUPPLIER-EMAIL.md`.

### Step 9: Launch approval
I send you the final checklist. You reply "approve launch". Then we switch off "coming soon", publish the 3 products and turn on Razorpay live.
