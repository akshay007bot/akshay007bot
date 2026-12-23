"""Market data. The Upstox client can only READ: it sends GET requests to the market-data paths below and
nothing else. There is no order code anywhere in TradePilot."""
import gzip
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta
from typing import NamedTuple

from .config import DATA, universe_file, universe_lines
from .timeutil import BAR, CLOSE, OPEN, Calendar, at

API = "https://api.upstox.com"
ALLOWED = ("/v3/historical-candle/", "/v2/market/holidays")
INSTRUMENTS = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz"


class Bar(NamedTuple):
    t: datetime
    o: float
    h: float
    l: float
    c: float
    v: float


class FeedError(Exception):
    pass


class RateLimiter:
    """Stays under Upstox's published 50/second, 500/minute and 2,000/30 minutes."""

    def __init__(self, limits=((1, 12), (60, 420), (1800, 1900))):
        self.limits, self.sent, self.lock = limits, deque(), threading.Lock()

    def wait(self):
        while True:
            with self.lock:
                now = time.monotonic()
                while self.sent and now - self.sent[0] > 1800:
                    self.sent.popleft()
                pause = 0.0
                for window, n in self.limits:
                    if len(self.sent) >= n and now - self.sent[-n] < window:
                        pause = max(pause, window - (now - self.sent[-n]))
                if pause <= 0:
                    self.sent.append(now)
                    return
            time.sleep(min(pause, 1.0) + 0.005)


def clean(raw: list) -> list:
    """Upstox candles (newest first) to sorted session bars, with bad prices refused."""
    out = {}
    for x in raw:
        t = datetime.fromisoformat(x[0]).replace(tzinfo=None)
        if not OPEN <= t.time() < CLOSE:
            continue  # drops the closing-auction rows after 15:30
        o, h, l, c, v = map(float, x[1:6])
        if min(o, h, l, c) <= 0 or h < max(o, c, l) or l > min(o, c):
            raise FeedError("impossible candle")
        out[t] = Bar(t, o, h, l, c, v)
    bars = [out[k] for k in sorted(out)]
    for a, b in zip(bars, bars[1:]):
        if a.t.date() == b.t.date() and abs(b.c / a.c - 1) > 0.20:
            raise FeedError("price jumped more than 20% in one bar")
    return bars


class UpstoxFeed:
    bar_minutes = 1  # an open position is checked on 1-minute bars

    def __init__(self, token: str = "", workers: int = 8):
        self.token, self.workers, self.limiter = token, workers, RateLimiter()

    def _get(self, path: str):
        if not path.startswith(ALLOWED):
            raise PermissionError(f"TradePilot is read-only; refused {path}")
        head = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
        if self.token:
            head["Authorization"] = "Bearer " + self.token
        err = None
        for i in range(3):
            self.limiter.wait()
            try:
                with urllib.request.urlopen(urllib.request.Request(API + path, headers=head), timeout=12) as r:
                    return json.load(r)["data"]
            except urllib.error.HTTPError as e:
                err = f"HTTP {e.code}"
                if e.code in (400, 401, 403, 404):
                    break
            except Exception as e:
                err = type(e).__name__
            time.sleep(0.5 * 2 ** i)
        raise FeedError(err)

    def _today(self, key: str, minutes: int) -> list:
        return clean(self._get(f"/v3/historical-candle/intraday/{urllib.parse.quote(key)}/minutes/{minutes}")["candles"])

    def history(self, key: str, start: date, end: date, minutes: int = 5) -> list:
        return clean(self._get(f"/v3/historical-candle/{urllib.parse.quote(key)}/minutes/{minutes}/{end}/{start}")["candles"])

    def holidays(self) -> list:
        return self._get("/v2/market/holidays")

    def scan_bars(self, keys: list, now: datetime, progress=lambda n: None):
        """({key: completed 5-minute bars}, {key: error})"""
        good, bad = {}, {}
        with ThreadPoolExecutor(self.workers) as ex:
            jobs = {ex.submit(self._today, k, 5): k for k in keys}
            for n, f in enumerate(as_completed(jobs), 1):
                k = jobs[f]
                try:
                    good[k] = [b for b in f.result() if b.t.date() == now.date() and b.t + BAR <= now]
                except Exception as e:
                    bad[k] = str(e)
                progress(n)
        return good, bad

    def last_price(self, key: str, now: datetime) -> float:
        bars = [b for b in self._today(key, 1) if b.t.date() == now.date()]
        if not bars or now - bars[-1].t > timedelta(minutes=5):
            raise FeedError("no fresh price")
        return bars[-1].c

    def position_bars(self, key: str, since: datetime, now: datetime) -> list:
        """Completed 1-minute bars that started at or after `since`. Uses history if `since` is an earlier day."""
        one = timedelta(minutes=1)
        src = self._today(key, 1) if since.date() == now.date() else self.history(key, since.date(), since.date(), 1)
        return [b for b in src if b.t >= since and b.t.date() == since.date() and b.t + one <= now]

    def day_bars(self, key: str, day: date) -> list:
        src = self._today(key, 5) if day == at(day, OPEN).date() and day == _today_ist() else self.history(key, day, day)
        return [b for b in src if b.t.date() == day]


def _today_ist() -> date:
    from .timeutil import ist_now
    return ist_now().date()


# ---------- saved history ----------
HIST = DATA / "history"


def _month_file(ym: str, key: str):
    return HIST / ym / (key.replace("|", "_") + ".json.gz")


def months(start: date, end: date) -> list:
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def download(feed: UpstoxFeed, keys: list, start: date, end: date, log=print):
    todo = []
    for ym in months(start, end):
        y, m = map(int, ym.split("-"))
        first, last = date(y, m, 1), (date(y + m // 12, m % 12 + 1, 1) - timedelta(days=1))
        todo += [(ym, k, first, min(last, end)) for k in keys if not _month_file(ym, k).exists()]
    failed = 0

    def one(job):
        ym, k, a, b = job
        bars = feed.history(k, a, b)
        f = _month_file(ym, k)
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(json.dumps([[b.t.isoformat(), *b[1:]] for b in bars]).encode()))
        tmp.replace(f)

    with ThreadPoolExecutor(feed.workers) as ex:
        jobs = [ex.submit(one, j) for j in todo]
        for n, f in enumerate(as_completed(jobs), 1):
            try:
                f.result()
            except Exception:
                failed += 1
            if n % 200 == 0 or n == len(todo):
                log(f"  {n}/{len(todo)} files, {failed} failed")
    return failed


class ReplayFeed:
    """Serves saved history, showing the engine only what had completed by `now`."""
    bar_minutes = 5

    def __init__(self, data: dict = None):
        self.data, self.month = data or {}, None  # {day: {key: [Bar]}}
        self.fixed = data is not None

    def _load(self, day: date):
        ym = f"{day:%Y-%m}"
        if self.fixed or self.month == ym:
            return
        self.month, self.data = ym, {}
        for f in sorted((HIST / ym).glob("*.json.gz")):
            key = f.name[:-8].replace("_", "|") if not f.name.startswith("NSE_") else "NSE_" + f.name[4:-8].replace("_", "|")
            for t, *v in json.loads(gzip.decompress(f.read_bytes())):
                b = Bar(datetime.fromisoformat(t), *v)
                self.data.setdefault(b.t.date(), {}).setdefault(key, []).append(b)

    def days(self, start: date, end: date) -> list:
        out = []
        for ym in months(start, end):
            self._load(date(*map(int, ym.split("-")), 1))
            out += [d for d in self.data if start <= d <= end]
        return sorted(set(out))

    def _bars(self, key, day):
        self._load(day)
        return self.data.get(day, {}).get(key, [])

    def scan_bars(self, keys, now, progress=lambda n: None):
        self._load(now.date())
        return {k: [b for b in self._bars(k, now.date()) if b.t + BAR <= now] for k in keys}, {}

    def last_price(self, key, now):
        b = next((b for b in self._bars(key, now.date()) if b.t <= now < b.t + BAR), None)
        if not b:
            raise FeedError("no fresh price")
        return b.o

    def position_bars(self, key, since, now):
        start = since.replace(minute=since.minute // 5 * 5, second=0, microsecond=0)
        return [b for b in self._bars(key, since.date()) if b.t >= start and b.t + BAR <= now]

    def day_bars(self, key, day):
        return self._bars(key, day)


# ---------- reference data ----------
def refresh_reference(feed: UpstoxFeed):
    """Universe (all stocks with futures on NSE, unless you supply universe.csv) and the holiday calendar."""
    DATA.mkdir(parents=True, exist_ok=True)
    f = DATA / "universe_auto.csv"
    if universe_file() == f and not f.exists():
        req = urllib.request.Request(INSTRUMENTS, headers={"User-Agent": "Mozilla/5.0"})
        rows = json.loads(gzip.decompress(urllib.request.urlopen(req, timeout=60).read()))
        names = {x["underlying_key"]: x["underlying_symbol"] for x in rows
                 if x.get("segment") == "NSE_FO" and x.get("instrument_type") == "FUT" and x.get("underlying_type") == "EQUITY"}
        f.write_text("".join(f"{s},{k}\n" for k, s in sorted(names.items(), key=lambda x: x[1])), encoding="utf-8")
    try:
        (DATA / "holidays.json").write_text(json.dumps(feed.holidays()), encoding="utf-8")
    except FeedError:
        pass  # keep the saved copy


def load_universe() -> dict:
    """{instrument key: symbol}. Lines are SYMBOL,NSE_EQ|ISIN"""
    out = {}
    for line in universe_lines():
        s, _, k = line.partition(",")
        if k.strip().startswith("NSE_EQ|"):
            out[k.strip()] = s.strip()
    return out


def load_calendar() -> Calendar:
    f = DATA / "holidays.json"
    return Calendar(json.loads(f.read_text(encoding="utf-8")) if f.exists() else [])
