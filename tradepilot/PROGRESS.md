# TradePilot (paper-only): build in progress, NOT runnable yet

Stand-in build for Upstox data, NSE intraday, Windows + Tkinter, Python standard library only. The original
"TradePilot AI" source was never available here; if it turns up, port these modules into it instead.

## Written, compiles, not tested
config, timeutil (IST clock, NSE calendar), costs, exits, risk, strategy (placeholder signal), feed (GET-only Upstox client, saved history, replay)

## Known fixes needed
- strategy.py: merge `breadth` and `breadth_below` into one function returning (above, below); simplify `breadth_ok`.
- feed.py: ReplayFeed._load decodes file names wrongly; use `name.rsplit("_", 1)` to rebuild `NSE_EQ|ISIN`.

## Still to write
1. store.py: sqlite (sessions, scans, signals, trades, events, meta)
2. engine.py: scheduled scans, one entry a day, position checks, restart recovery, shadow log of rejected signals
3. status.py: banner, warm-up/coverage strip, end-of-day verdict (VALID NO-TRADE vs INCOMPLETE)
4. watchdog.py: separate process; sound/Telegram alerts, restart engine, keep PC awake, optional dead-man ping
5. research.py: backtest, slippage stress on identical fills, breadth test against 10,000 matched random subsets, 150-trade forward gate
6. gui.py, command line, run.bat, tests, README

## Facts already checked (23 Dec 2026)
- Upstox candle and holiday endpoints answered without a token. Minute rows after 15:30 are the closing auction; drop them.
- Upstox intraday brokerage: lower of Rs 20 or 0.1% per order. Limits: 50/s, 500/min, 2,000/30 min.
- A free read-only analytics token lasts 1 year.
- With scans every 10 min from 09:20, only 25 bars are complete at 11:20, so the first scan that can enter is 11:30, not 11:25.
- Python 3.12 has Tk in the cloud container: `apt-get install python3-tk`, then /usr/bin/python3.12.
