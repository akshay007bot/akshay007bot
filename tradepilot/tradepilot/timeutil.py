"""All datetimes in TradePilot are naive IST, so a PC set to another time zone still works."""
import time as _t
from datetime import date, datetime, time, timedelta, timezone

from .config import Config, hm

OPEN, CLOSE = time(9, 15), time(15, 30)
BAR = timedelta(minutes=5)


def ist_now() -> datetime:
    return (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).replace(tzinfo=None)


def iso(d) -> str:
    return d.isoformat(timespec="seconds") if isinstance(d, datetime) else d.isoformat()


def parse(s: str) -> datetime:
    return datetime.fromisoformat(s)


def at(day: date, t) -> datetime:
    return datetime.combine(day, hm(t) if isinstance(t, str) else t)


def scan_times(day: date, cfg: Config) -> list:
    """Every scheduled scan from scan_start through the entry cutoff."""
    t, end, out = at(day, cfg.scan_start), at(day, cfg.entry_cutoff), []
    while t <= end:
        out.append(t)
        t += timedelta(minutes=cfg.scan_every_min)
    return out


def bars_completed(now: datetime) -> int:
    """How many 5-minute bars of the session have finished by `now`."""
    start = at(now.date(), OPEN)
    return max(0, min(75, int((now - start) // BAR)))


def is_eligible(sched: datetime, cfg: Config) -> bool:
    return bars_completed(sched) >= cfg.min_bars


def first_eligible(day: date, cfg: Config):
    return next((t for t in scan_times(day, cfg) if is_eligible(t, cfg)), None)


class RealClock:
    speed = 1.0

    def now(self) -> datetime:
        return ist_now()

    def sleep(self, sec: float):
        _t.sleep(sec)


class ReplayClock:
    """Plays a past day faster than real time. Parameters are stored so the window shows the same clock."""

    def __init__(self, start: datetime, speed: float, t0: float = None):
        self.start, self.speed, self.t0 = start, speed, t0 if t0 is not None else _t.time()

    def now(self) -> datetime:
        return self.start + timedelta(seconds=(_t.time() - self.t0) * self.speed)

    def sleep(self, sec: float):
        _t.sleep(min(sec, 0.2))


class ManualClock:
    speed = 1.0

    def __init__(self, now: datetime):
        self.t = now

    def now(self) -> datetime:
        return self.t

    def sleep(self, sec: float):
        pass


class Calendar:
    """NSE trading days. Only a normal 09:15-15:30 session counts as open (so Muhurat trading does not)."""

    def __init__(self, items: list = ()):
        self.closed, self.special = {}, {}
        for x in items or ():
            nse = next((o for o in x.get("open_exchanges", []) if o["exchange"] == "NSE"), None)
            if nse:
                s, e = (datetime.fromtimestamp(nse[k] / 1000, timezone.utc) + timedelta(hours=5, minutes=30)
                        for k in ("start_time", "end_time"))
                normal = s.time() <= OPEN and e.time() >= CLOSE
                self.special[x["date"]] = normal
                if not normal:
                    self.closed[x["date"]] = x["description"]
            elif "NSE" in x.get("closed_exchanges", []):
                self.closed[x["date"]] = x["description"]

    def reason_closed(self, day: date) -> str:
        k = day.isoformat()
        if k in self.closed:
            return self.closed[k]
        if day.weekday() >= 5 and not self.special.get(k):
            return "Weekend"
        return ""

    def is_open(self, day: date) -> bool:
        return not self.reason_closed(day)
