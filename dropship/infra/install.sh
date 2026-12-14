#!/usr/bin/env bash
# One-command server setup for a fresh Ubuntu 22.04/24.04 server (Oracle Cloud Always Free).
#   curl -fsSL https://raw.githubusercontent.com/<you>/<repo>/<branch>/dropship/infra/install.sh | sudo bash
# or, after cloning the repo:  sudo bash dropship/infra/install.sh
# Safe to run again: it keeps existing secrets.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "Please run with sudo"; exit 1; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
say() { printf "\n\033[1;32m==> %s\033[0m\n" "$*"; }

say "1/7 System updates and security basics"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq ca-certificates curl git fail2ban unattended-upgrades iptables-persistent openssl >/dev/null
dpkg-reconfigure -f noninteractive unattended-upgrades
systemctl enable --now fail2ban
# SSH: keys only
sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication no/' /etc/ssh/sshd_config
systemctl reload ssh || systemctl reload sshd || true

say "2/7 Swap (helps small servers)"
if ! swapon --show | grep -q swapfile; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

say "3/7 Docker"
if ! command -v docker >/dev/null; then curl -fsSL https://get.docker.com | sh >/dev/null; fi
systemctl enable --now docker

say "4/7 Firewall: open only web ports 80/443 (Oracle images block them by default)"
for p in 80 443; do
  iptables -C INPUT -p tcp --dport $p -j ACCEPT 2>/dev/null || iptables -I INPUT 5 -p tcp --dport $p -m state --state NEW -j ACCEPT
done
netfilter-persistent save >/dev/null

say "5/7 Secrets (created once, stored only in $HERE/.env)"
[ -f .env ] || cp .env.example .env
chmod 600 .env
setval() { grep -q "^$1=" .env && sed -i "s|^$1=.*|$1=$2|" .env || echo "$1=$2" >> .env; }
getval() { grep "^$1=" .env | cut -d= -f2- || true; }
for k in DB_PASSWORD DB_ROOT_PASSWORD N8N_ENCRYPTION_KEY OPS_TOKEN; do
  [ -n "$(getval $k)" ] || setval $k "$(openssl rand -hex 24)"
done
ask() { # ask VAR "question" (keeps current value if you just press Enter)
  local cur; cur="$(getval "$1")"; local ans=""
  if [ -t 0 ] || [ -e /dev/tty ]; then read -r -p "$2 [${cur}]: " ans </dev/tty || true; fi
  [ -n "$ans" ] && setval "$1" "$ans" || true
}
ask STORE_DOMAIN "Your shop domain (e.g. rasoiware.in)"
ask N8N_DOMAIN "Automation dashboard address (e.g. ops.rasoiware.in)"
ask TELEGRAM_BOT_TOKEN "Telegram bot token from @BotFather (paste, it stays on this server)"
ask TELEGRAM_OWNER_ID "Your Telegram user id (number from @userinfobot)"
if [ -z "$(getval N8N_ADMIN_HASH)" ]; then
  PW="$(openssl rand -base64 18 | tr -d '/+=')"
  HASH="$(docker run --rm caddy:2-alpine caddy hash-password --plaintext "$PW")"
  setval N8N_ADMIN_HASH "'$HASH'"
  echo "$PW" > /root/n8n-dashboard-password.txt && chmod 600 /root/n8n-dashboard-password.txt
  echo "Dashboard password saved to /root/n8n-dashboard-password.txt (user: owner)"
fi

say "6/7 Start everything"
mkdir -p backups
chown -R 33:33 config  # shared by the WordPress tool and the ops bot (uid 33)
docker compose up -d --build
for i in $(seq 1 40); do docker compose exec -T n8n wget -qO- http://127.0.0.1:5678/healthz >/dev/null 2>&1 && break; sleep 3; done
# Load the automation workflows into n8n and switch them on
docker compose exec -T n8n sh -c 'for f in /workflows/*.json; do n8n import:workflow --input="$f"; done' || true
for id in rwErrorHandler01 rwOrderSync00001 rwInventory00001 rwHealth00000001 rwDailyReport001 rwContent0000001 rwShipments00001; do
  docker compose exec -T n8n n8n publish:workflow --id=$id || true
done

say "7/7 Nightly backup at 02:30"
( crontab -l 2>/dev/null | grep -v rasoiware-backup; echo "30 2 * * * cd $HERE && ./backup.sh >> /var/log/rasoiware-backup.log 2>&1 # rasoiware-backup" ) | crontab -

say "Done. Next: sudo docker compose -f $HERE/docker-compose.yml run --rm wpcli bash /store/setup-store.sh"
docker compose ps
