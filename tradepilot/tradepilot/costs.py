from .config import Config


def fees(buy_value: float, sell_value: float, c: Config) -> float:
    brok = sum(min(c.brokerage_flat, v * c.brokerage_pct / 100) for v in (buy_value, sell_value))
    turn = buy_value + sell_value
    exch, sebi = turn * c.exchange_pct / 100, turn * c.sebi_pct / 100
    return (brok + exch + sebi) * (1 + c.gst_pct / 100) + sell_value * c.stt_sell_pct / 100 + buy_value * c.stamp_buy_pct / 100


def slippage(value: float, c: Config) -> float:
    return value * c.slippage_bps / 10000


def round_trip(value: float, c: Config) -> float:
    """Expected fees plus slippage for entering and leaving a position of this value."""
    return fees(value, value, c) + slippage(2 * value, c)
