from .config import Config


def size(price: float, stop_dist: float, equity: float, c: Config) -> int:
    """Whole shares, limited by both the risk budget and the exposure cap."""
    if price <= 0 or stop_dist <= 0 or equity <= 0:
        return 0
    return int(min(equity * c.risk_pct / 100 / stop_dist, equity * c.max_exposure_pct / 100 / price))


def lock_reason(day_pnl: float, week_pnl: float, day_start: float, week_start: float, c: Config) -> str:
    if week_pnl <= -week_start * c.weekly_loss_pct / 100:
        return "Weekly loss limit reached"
    if day_pnl <= -day_start * c.daily_loss_pct / 100:
        return "Daily loss limit reached"
    return ""
