#!/bin/sh
# Builds the shop. Safe to run again (updates instead of duplicating).
# Run on the server:  docker compose run --rm wpcli sh /store/setup-store.sh
set -eu
cd /var/www/html
if [ -f /config/business.env ]; then
  while IFS='=' read -r k v; do
    case "$k" in ''|\#*) continue;; esac
    export "$k=$v"
  done < /config/business.env
fi
STORE_URL="${STORE_URL:-http://localhost}"
ADMIN_EMAIL="${ADMIN_EMAIL:-owner@example.com}"

if ! wp core is-installed 2>/dev/null; then
  PW=$(head -c 18 /dev/urandom | base64 | tr -d '/+=')
  ( umask 077; echo "user: rw_owner  password: $PW" > /config/wp-admin-login.txt )
  wp core install --url="$STORE_URL" --title="Rasoiware" --admin_user=rw_owner \
     --admin_password="$PW" --admin_email="$ADMIN_EMAIL" --skip-email
  echo "WordPress admin login saved to infra/config/wp-admin-login.txt"
fi
# Always run the newest WordPress (current WooCommerce needs it)
wp core update && wp core update-db
wp option update blogdescription "Small tools for a calmer Indian kitchen"
wp option update timezone_string "Asia/Kolkata"
wp option update permalink_structure "/%postname%/"
wp rewrite flush --hard 2>/dev/null || true

for pl in woocommerce woo-razorpay limit-login-attempts-reloaded; do
  wp plugin is-installed "$pl" || wp plugin install "$pl"
  wp plugin is-active "$pl" || wp plugin activate "$pl"
done
wp theme is-active storefront || wp theme install storefront --activate
wp plugin delete hello akismet 2>/dev/null || true

mkdir -p wp-content/mu-plugins && cp /store/mu-plugins/*.php wp-content/mu-plugins/
wp eval-file /store/setup.php
echo "Store setup complete."
