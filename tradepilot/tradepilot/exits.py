"""One set of exit rules, used by the live paper engine, the replay and the shadow log."""
from datetime import time


def check_bar(side: str, stop: float, target: float, bar):
    """(price, reason) if this bar closes the position. Pessimistic: the stop wins when a bar touches both,
    and a bar that opens beyond the stop fills at the open."""
    if side == "LONG":
        if bar.l <= stop:
            return min(stop, bar.o), "stop"
        if bar.h >= target:
            return target, "target"
    else:
        if bar.h >= stop:
            return max(stop, bar.o), "stop"
        if bar.l <= target:
            return target, "target"
    return None


def walk(side: str, stop: float, target: float, bars: list, square_off: time):
    """(price, time, reason) over completed bars that start at or after entry."""
    last = None
    for b in bars:
        if b.t.time() >= square_off:
            return b.o, b.t, "square-off"
        hit = check_bar(side, stop, target, b)
        if hit:
            return hit[0], b.t, hit[1]
        last = b
    return (last.c, last.t, "last price") if last else None
