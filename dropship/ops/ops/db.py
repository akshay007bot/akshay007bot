"""SQLite storage. One file, easy to back up. Unique keys stop duplicates."""
import sqlite3
import threading
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY, key TEXT UNIQUE, kind TEXT, severity TEXT,
  title TEXT, body TEXT, created REAL, notified INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS approvals (
  id INTEGER PRIMARY KEY, key TEXT UNIQUE, kind TEXT, ref TEXT, title TEXT,
  body TEXT, status TEXT DEFAULT 'pending', created REAL, decided REAL,
  tg_message_id INTEGER);
CREATE TABLE IF NOT EXISTS orders (
  woo_id INTEGER PRIMARY KEY, number TEXT, status TEXT, total REAL,
  shipping_total REAL, payment_method TEXT, transaction_id TEXT,
  created TEXT, modified TEXT, customer TEXT, items TEXT,
  refunded REAL DEFAULT 0, cost_estimate REAL DEFAULT 0,
  fulfil_state TEXT DEFAULT 'new', supplier_ref TEXT, tracking TEXT);
CREATE TABLE IF NOT EXISTS expenses (
  id INTEGER PRIMARY KEY, ts REAL, amount REAL, category TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT, ts REAL);
"""

MIGRATIONS = [("attempts", "INTEGER DEFAULT 0"), ("submitted_ts", "REAL"), ("shipped_ts", "REAL"),
              ("last_error", "TEXT"), ("flags", "TEXT")]


class DB:
    def __init__(self, path):
        self.lock = threading.RLock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(SCHEMA)
        cols = {r[1] for r in self.conn.execute("PRAGMA table_info(orders)")}
        for col, typ in MIGRATIONS:  # add new columns to databases made by older versions
            if col not in cols:
                self.conn.execute(f"ALTER TABLE orders ADD COLUMN {col} {typ}")
        self.conn.commit()

    def q(self, sql, args=()):
        with self.lock:
            return self.conn.execute(sql, args).fetchall()

    def x(self, sql, args=()):
        with self.lock:
            cur = self.conn.execute(sql, args)
            self.conn.commit()
            return cur

    # key/value state
    def get(self, key, default=None):
        r = self.q("SELECT value FROM state WHERE key=?", (key,))
        return r[0]["value"] if r else default

    def set(self, key, value):
        self.x("INSERT INTO state(key,value,ts) VALUES(?,?,?) "
               "ON CONFLICT(key) DO UPDATE SET value=excluded.value, ts=excluded.ts",
               (key, str(value), time.time()))
