"""
Telegram Notifier
------------------
BotFather se bot bana kar token .env me daalein (TELEGRAM_BOT_TOKEN),
aur apni chat_id (TELEGRAM_CHAT_ID) bhi daalein.

Chat ID pata karne ka tareeqa:
1. Apne bot ko Telegram par /start karein
2. Browser me kholein: https://api.telegram.org/bot<TOKEN>/getUpdates
3. "chat":{"id": ...} wahan mil jayegi
"""
import os
import requests

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

API_BASE = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def send_message(text: str) -> bool:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[telegram] BOT_TOKEN/CHAT_ID missing in .env — skipping send.")
        return False
    try:
        resp = requests.post(
            f"{API_BASE}/sendMessage",
            data={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=10,
        )
        resp.raise_for_status()
        return True
    except Exception as e:
        print(f"[telegram] send_message failed: {e}")
        return False


def send_photo(photo_url: str, caption: str = "") -> bool:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[telegram] BOT_TOKEN/CHAT_ID missing in .env — skipping send.")
        return False
    try:
        resp = requests.post(
            f"{API_BASE}/sendPhoto",
            data={
                "chat_id": TELEGRAM_CHAT_ID,
                "photo": photo_url,
                "caption": caption,
                "parse_mode": "HTML",
            },
            timeout=15,
        )
        resp.raise_for_status()
        return True
    except Exception as e:
        print(f"[telegram] send_photo failed: {e}")
        return False


def format_forex_alert(event: dict) -> str:
    impact_emoji = {"high": "🔴", "medium": "🟠", "low": "🟡"}.get(event.get("impact"), "⚪")
    return (
        f"{impact_emoji} <b>ForexFactory Alert</b>\n"
        f"<b>Event:</b> {event['name']}\n"
        f"<b>Currency:</b> {event['currency']}\n"
        f"<b>Impact:</b> {event['impact'].upper()}\n"
        f"<b>Time:</b> {event.get('time_str')}\n"
        f"<b>Forecast:</b> {event.get('forecast') or '—'}\n"
        f"<b>Previous:</b> {event.get('previous') or '—'}\n"
        f"<b>Actual:</b> {event.get('actual') or '—'}"
    )


if __name__ == "__main__":
    # Quick test: python -m app.notifiers.telegram
    ok = send_message("✅ Test alert — Forex Alert System se connect ho gaya!")
    print("Sent!" if ok else "Failed — .env check karein.")
