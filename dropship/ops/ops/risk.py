"""Checks every order before it goes to the supplier. Nothing here moves money."""
import re

from . import http

PIN = re.compile(r"^[1-9][0-9]{5}$")


def phone10(p):
    d = re.sub(r"\D", "", p or "")
    if len(d) == 12 and d.startswith("91"):
        d = d[2:]
    if len(d) == 11 and d.startswith("0"):
        d = d[1:]
    return d


def address_problems(s):
    """Problems with a shipping address (list of plain-English strings)."""
    out = []
    if not (s.get("first_name") or "").strip():
        out.append("no name")
    if len(((s.get("address_1") or "") + " " + (s.get("address_2") or "")).strip()) < 8:
        out.append("address too short")
    if not (s.get("city") or "").strip():
        out.append("no city")
    if not (s.get("state") or "").strip():
        out.append("no state")
    if not PIN.match((s.get("postcode") or "").strip()):
        out.append(f"PIN code '{s.get('postcode', '')}' is not a valid 6-digit Indian PIN")
    if not re.match(r"^[6-9][0-9]{9}$", phone10(s.get("phone"))):
        out.append(f"phone '{s.get('phone', '')}' is not a valid Indian mobile number")
    if (s.get("country") or "IN") != "IN":
        out.append("not an Indian address")
    return out


def order_flags(o, ship, recent_same_phone, cfg):
    flags = address_problems(ship)
    total = float(o.get("total") or 0)
    if total >= cfg.high_value_inr:
        flags.append(f"high value (₹{total:.0f} ≥ ₹{cfg.high_value_inr:.0f})")
    qty = sum(int(li.get("quantity") or 0) for li in o.get("line_items", []))
    if qty > cfg.max_qty:
        flags.append(f"{qty} items in one order")
    if recent_same_phone:
        flags.append(f"same phone ordered {recent_same_phone} other time(s) in 24 h (possible duplicate)")
    b = o.get("billing") or {}
    if b.get("email") and re.search(r"(mailinator|tempmail|10minutemail|guerrillamail|yopmail)\.", b["email"], re.I):
        flags.append("disposable email address")
    return flags


class Razorpay:
    """Optional second check: asks Razorpay itself whether the payment was captured
    for the right amount. Needs RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET (read-only use)."""

    def __init__(self, cfg):
        self.cfg = cfg

    @property
    def enabled(self):
        return bool(self.cfg.razorpay_key_id and self.cfg.razorpay_key_secret)

    def verify(self, payment_id, amount_inr):
        """Return (ok, reason)."""
        if not re.match(r"^pay_[A-Za-z0-9]{6,}$", payment_id or ""):
            return False, f"'{payment_id}' is not a Razorpay payment id"
        try:
            _, p = http.request("GET", f"https://api.razorpay.com/v1/payments/{payment_id}",
                                auth=(self.cfg.razorpay_key_id, self.cfg.razorpay_key_secret), timeout=20)
        except http.HTTPError as e:
            return False, f"Razorpay lookup failed ({e.status})"
        except OSError as e:
            return None, f"Razorpay unreachable: {e}"  # None = try again later
        if p.get("status") != "captured":
            return False, f"Razorpay status is '{p.get('status')}', not captured"
        if int(p.get("amount", -1)) != round(float(amount_inr) * 100):
            return False, f"amount mismatch: Razorpay ₹{int(p.get('amount', 0)) / 100:.2f}, order ₹{float(amount_inr):.2f}"
        if p.get("currency", "INR") != "INR":
            return False, "currency is not INR"
        return True, "captured"
