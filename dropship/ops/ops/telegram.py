"""Telegram Bot API client. Uses long-polling: no public web address needed."""
import logging

from . import http

log = logging.getLogger("telegram")


class Telegram:
    def __init__(self, cfg):
        self.cfg = cfg
        self.base = f"{cfg.tg_api}/bot{cfg.tg_token}"

    @property
    def enabled(self):
        return bool(self.cfg.tg_token and self.cfg.tg_owner_id)

    def call(self, method, payload=None, timeout=20):
        _, r = http.request("POST", f"{self.base}/{method}", body=payload or {}, timeout=timeout)
        if not isinstance(r, dict) or not r.get("ok"):
            raise RuntimeError(f"Telegram {method} failed")
        return r["result"]

    def send(self, text, buttons=None):
        """Send a message to the owner only. buttons: [[(label, callback_data), ...], ...]"""
        if not self.enabled:
            log.warning("Telegram not configured; message not sent: %s", text[:80])
            return None
        payload = {"chat_id": self.cfg.tg_owner_id, "text": text[:4000],
                   "parse_mode": "HTML", "disable_web_page_preview": True}
        if buttons:
            payload["reply_markup"] = {"inline_keyboard": [
                [{"text": t, "callback_data": d} for t, d in row] for row in buttons]}
        return self.call("sendMessage", payload)

    def updates(self, offset, timeout=25):
        return self.call("getUpdates", {"offset": offset, "timeout": timeout,
                                        "allowed_updates": ["message", "callback_query"]},
                         timeout=timeout + 10)

    def answer_callback(self, cb_id, text):
        try:
            self.call("answerCallbackQuery", {"callback_query_id": cb_id, "text": text[:190]})
        except Exception:
            log.exception("answerCallbackQuery failed")

    def clear_buttons(self, message_id, note):
        try:
            self.call("editMessageReplyMarkup", {"chat_id": self.cfg.tg_owner_id,
                                                  "message_id": message_id,
                                                  "reply_markup": {"inline_keyboard": []}})
            self.send(note)
        except Exception:
            log.exception("editMessageReplyMarkup failed")
