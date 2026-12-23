"""The entry signal. Replace `evaluate` to plug in another strategy; everything else stays the same.

Default: session breakout with estimated pressure. This is a stand-in, NOT a proven edge.
"Pressure" is estimated from where each candle closes in its range, weighted by volume. It is not order-flow data.
"""
from typing import NamedTuple, Optional

from .config import Config


class Signal(NamedTuple):
    side: str
    ref: float
    stop_dist: float
    score: float
    pressure: float
    rel_volume: float


def pressure(bars: list) -> float:
    vol = sum(b.v for b in bars)
    if not vol:
        return 0.0
    return sum(b.v * (2 * b.c - b.h - b.l) / (b.h - b.l) for b in bars if b.h > b.l) / vol


def evaluate(bars: list, c: Config) -> Optional[Signal]:
    """`bars` are the session's completed 5-minute bars, oldest first. Nothing later may be used."""
    if len(bars) < c.min_bars:
        return None
    last, prior = bars[-1], bars[:-1]
    if last.c > max(b.h for b in prior):
        side, sign = "LONG", 1
    elif c.allow_short and last.c < min(b.l for b in prior):
        side, sign = "SHORT", -1
    else:
        return None
    press = pressure(bars[-6:]) * sign
    avg = sum(b.v for b in prior) / len(prior)
    relv = (bars[-1].v + bars[-2].v) / 2 / avg if avg else 0
    if press < c.pressure_min or relv < c.rel_volume_min:
        return None
    tr = [max(b.h, p.c) - min(b.l, p.c) for p, b in zip(bars[-15:-1], bars[-14:])]
    stop = max(c.stop_atr * sum(tr) / len(tr), last.c * c.stop_min_pct / 100)
    return Signal(side, last.c, stop, press * min(relv, 5), press, relv)


def breadth(day_bars: dict) -> Optional[float]:
    """Percent of active stocks trading above their session open."""
    n = [b[-1].c > b[0].o for b in day_bars.values() if b]
    return 100 * sum(n) / len(n) if n else None


def breadth_ok(side: str, pct: Optional[float], day_bars_below: Optional[float], c: Config) -> bool:
    v = pct if side == "LONG" else day_bars_below
    return v is not None and v >= c.breadth_min_pct


def breadth_below(day_bars: dict) -> Optional[float]:
    n = [b[-1].c < b[0].o for b in day_bars.values() if b]
    return 100 * sum(n) / len(n) if n else None
