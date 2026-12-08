#!/usr/bin/env bash
# Nightly backup: database, WordPress files, n8n and ops data. Keeps 14 days.
# Installed as a cron job by install.sh. Run by hand any time: sudo ./backup.sh
set -euo pipefail
umask 077  # backups contain customer data
cd "$(dirname "$0")"
set -a; . ./.env; set +a
OUT=./backups; mkdir -p "$OUT"; TS=$(date +%Y%m%d-%H%M)
docker compose exec -T db mariadb-dump -uroot -p"$DB_ROOT_PASSWORD" --single-transaction wordpress | gzip > "$OUT/db-$TS.sql.gz"
for v in wp_data n8n_data ops_data; do
  docker run --rm --entrypoint tar -v rasoiware_$v:/src:ro -v "$PWD/backups":/out caddy:2-alpine czf /out/$v-$TS.tgz -C /src .
done
cp .env "$OUT/env-$TS.backup" && chmod 600 "$OUT/env-$TS.backup"
find "$OUT" -type f -mtime +14 -delete
# Off-site copy (recommended): if rclone is configured with a remote called "offsite",
# the folder is mirrored there (e.g. a free Google Drive or Oracle Object Storage).
if command -v rclone >/dev/null && rclone listremotes | grep -q '^offsite:'; then
  rclone sync "$OUT" offsite:rasoiware-backups --max-age 15d
fi
echo "backup ok $TS"
