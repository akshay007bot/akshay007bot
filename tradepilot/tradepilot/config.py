"""Settings. Defaults are here; put overrides in config.json next to run.bat."""
import dataclasses
import hashlib
import json
import os
from dataclasses import dataclass
from datetime import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("TRADEPILOT_DATA", ROOT / "data"))


def hm(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


@dataclass(frozen=True)
class Config:
    # account (simulated rupees)
    capital: float = 30000
    risk_pct: float = 0.5
    daily_loss_pct: float = 1.0
    weekly_loss_pct: float = 2.0
    max_exposure_pct: float = 50
    max_entries_per_day: int = 1
    # schedule (IST)
    scan_start: str = "09:20"
    scan_every_min: int = 10
    min_bars: int = 26
    entry_cutoff: str = "14:30"
    square_off: str = "15:10"
    # strategy
    pressure_min: float = 0.20
    rel_volume_min: float = 1.5
    stop_atr: float = 1.5
    stop_min_pct: float = 0.4
    target_r: float = 2.0
    allow_short: bool = True
    # filters: "enforce" blocks the trade, "shadow" only records what it would have done, "off" skips it
    cost_gate: str = "enforce"
    cost_gate_pct: float = 10
    breadth_gate: str = "shadow"
    breadth_min_pct: float = 60
    # costs. Upstox equity intraday, checked 23 Dec 2026 on upstox.com/brokerage-charges
    brokerage_flat: float = 20
    brokerage_pct: float = 0.1
    stt_sell_pct: float = 0.025
    exchange_pct: float = 0.00307
    sebi_pct: float = 0.0001
    stamp_buy_pct: float = 0.003
    gst_pct: float = 18
    slippage_bps: float = 5  # per side
    # data quality
    min_coverage_pct: float = 90
    # monitoring
    scan_grace_sec: int = 120
    heartbeat_dead_sec: int = 120
    settle_sec: int = 8
    max_auto_restarts: int = 5
    # forward test
    gate_trades: int = 150

    # these change what gets traded, so changing one starts a new forward test
    MONITOR_ONLY = ("scan_grace_sec", "heartbeat_dead_sec", "settle_sec", "max_auto_restarts", "gate_trades")

    def __post_init__(self):
        for f in ("cost_gate", "breadth_gate"):
            if getattr(self, f) not in ("enforce", "shadow", "off"):
                raise ValueError(f"{f} must be enforce, shadow or off")
        for f in ("capital", "risk_pct", "daily_loss_pct", "weekly_loss_pct", "max_exposure_pct",
                  "scan_every_min", "min_bars", "stop_atr", "stop_min_pct", "target_r", "gate_trades"):
            if getattr(self, f) <= 0:
                raise ValueError(f"{f} must be above zero")
        if self.max_exposure_pct > 100:
            raise ValueError("max_exposure_pct above 100 means leverage, which TradePilot does not allow")
        if not hm(self.scan_start) < hm(self.entry_cutoff) < hm(self.square_off) <= time(15, 15):
            raise ValueError("times must run scan_start < entry_cutoff < square_off <= 15:15")

    def fingerprint(self) -> str:
        """Identifies the exact strategy. Forward results from different fingerprints are never mixed."""
        d = {k: v for k, v in dataclasses.asdict(self).items() if k not in self.MONITOR_ONLY}
        h = hashlib.sha256(json.dumps(d, sort_keys=True).encode())
        for name in ("strategy.py", "risk.py", "costs.py", "exits.py"):
            h.update((Path(__file__).parent / name).read_text(encoding="utf-8").encode())
        for line in universe_lines():
            h.update(line.encode())
        return h.hexdigest()[:10]


def universe_file() -> Path:
    mine = ROOT / "universe.csv"
    return mine if mine.exists() else DATA / "universe_auto.csv"


def universe_lines() -> list:
    f = universe_file()
    return sorted(x.strip() for x in f.read_text(encoding="utf-8").splitlines() if x.strip()) if f.exists() else []


def load_config(path: Path = None, **over) -> Config:
    path = path or ROOT / "config.json"
    d = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    known = {f.name for f in dataclasses.fields(Config)}
    bad = set(d) - known
    if bad:
        raise ValueError(f"config.json has unknown settings: {', '.join(sorted(bad))}")
    return Config(**{**d, **over})


def secrets() -> dict:
    """Optional: upstox_token (read-only analytics token), telegram_token, telegram_chat, deadman_url."""
    f = ROOT / "secrets.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for k in ("upstox_token", "telegram_token", "telegram_chat", "deadman_url"):
        d[k] = os.environ.get("TRADEPILOT_" + k.upper(), d.get(k, ""))
    return d
