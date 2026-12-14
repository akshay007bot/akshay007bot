"""All settings come from environment variables (set in infra/.env, never committed)."""
import os


def _env(name, default=None, cast=str):
    v = os.environ.get(name)
    if v is None or v == "":
        return default
    return cast(v)


def _read_env_file(path):
    out = {}
    try:
        with open(path) as f:
            for line in f:
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    out[k] = v
    except OSError:
        pass
    return out


class Config:
    def __init__(self):
        # Telegram
        self.tg_token = _env("TELEGRAM_BOT_TOKEN", "")
        self.tg_owner_id = _env("TELEGRAM_OWNER_ID", 0, int)
        self.tg_api = _env("TELEGRAM_API_BASE", "https://api.telegram.org")
        # Internal API (only reachable inside the Docker network)
        self.ops_token = _env("OPS_TOKEN", "")
        self.listen_host = _env("OPS_LISTEN_HOST", "0.0.0.0")
        self.listen_port = _env("OPS_LISTEN_PORT", 8080, int)
        # WooCommerce
        self.woo_url = _env("WOO_URL", "http://wordpress").rstrip("/")
        self.woo_key = _env("WOO_CONSUMER_KEY", "")
        self.woo_secret = _env("WOO_CONSUMER_SECRET", "")
        if not self.woo_key:  # written by store/setup-store.sh
            kv = _read_env_file(_env("WOO_KEYS_FILE", "/config/woo-keys.env"))
            self.woo_key = kv.get("WOO_CONSUMER_KEY", "")
            self.woo_secret = kv.get("WOO_CONSUMER_SECRET", "")
        self.store_public_url = _env("STORE_PUBLIC_URL", "").rstrip("/")
        # Health targets
        self.n8n_health_url = _env("N8N_HEALTH_URL", "http://n8n:5678/healthz")
        self.backup_dir = _env("BACKUP_DIR", "/backups")
        self.backup_max_age_h = _env("BACKUP_MAX_AGE_HOURS", 30, int)
        self.scheduler_silence_min = _env("SCHEDULER_SILENCE_MINUTES", 20, int)
        # Money
        self.starting_capital = _env("STARTING_CAPITAL_INR", 5000.0, float)
        self.gateway_fee_pct = _env("GATEWAY_FEE_PCT", 2.36, float)  # 2% + 18% GST
        self.supplier_ship_inr = _env("SUPPLIER_SHIPPING_INR", 50.0, float)  # Qikink surface, per 500 g
        self.cod_fee_inr = _env("SUPPLIER_COD_FEE_INR", 40.12, float)  # Qikink COD charge per order
        self.gst_rate_pct = _env("GST_RATE_PCT", 0.0, float)  # set only after GST registration
        # Supplier: Qikink (keys live only in infra/.env on the server)
        self.qikink_client_id = _env("QIKINK_CLIENT_ID", "")
        self.qikink_secret = _env("QIKINK_CLIENT_SECRET", "")
        self.qikink_live = _env("QIKINK_LIVE", "0") == "1"  # 0 = sandbox (default)
        self.qikink_base = _env("QIKINK_BASE_URL", "")  # tests only
        self.auto_fulfil = _env("AUTO_FULFIL", "1") == "1"
        self.daily_supplier_limit_inr = _env("DAILY_SUPPLIER_LIMIT_INR", 2000.0, float)
        self.fulfil_max_attempts = _env("FULFIL_MAX_ATTEMPTS", 5, int)
        self.ship_delay_days = _env("SHIP_DELAY_DAYS", 4, int)  # no AWB after this = alert
        self.deliver_delay_days = _env("DELIVER_DELAY_DAYS", 9, int)
        # Risk checks
        self.high_value_inr = _env("HIGH_VALUE_INR", 2500.0, float)
        self.max_qty = _env("MAX_ITEMS_PER_ORDER", 5, int)
        # Optional payment double-check (read-only API use)
        self.razorpay_key_id = _env("RAZORPAY_KEY_ID", "")
        self.razorpay_key_secret = _env("RAZORPAY_KEY_SECRET", "")
        self.price_alert_pct = _env("PRICE_ALERT_PCT", 5.0, float)
        # Paths
        self.db_path = _env("OPS_DB", "/data/ops.sqlite3")
        self.products_file = _env("PRODUCTS_FILE", "/config/products.json")
        # Optional local LLM for content drafts
        self.ollama_url = _env("OLLAMA_URL", "")
        self.tz_offset_min = _env("TZ_OFFSET_MINUTES", 330, int)  # IST
