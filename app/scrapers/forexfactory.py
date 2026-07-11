"""
ForexFactory Economic Calendar Scraper
----------------------------------------
Public calendar page (https://www.forexfactory.com/calendar) ko fetch karke
parse karta hai. NOTE: ForexFactory apna HTML structure kabhi kabhi change
karta hai aur bot-detection (Cloudflare) bhi lagata hai — agar scraping
fail ho ya blocked ho jaye, to selectors update karne padenge ya
headers/proxy adjust karne padenge. Personal/non-commercial use ke liye
hi use karein aur unki robots.txt / ToS respect karein.
"""
import re
from datetime import datetime, timezone
from typing import List, Dict, Optional

import requests
from bs4 import BeautifulSoup

CALENDAR_URL = "https://www.forexfactory.com/calendar?day=today"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

IMPACT_MAP = {
    "high": "high",
    "medium": "medium",
    "low": "low",
    "holiday": "holiday",
}


def fetch_calendar_html(url: str = CALENDAR_URL) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def _clean(text: Optional[str]) -> Optional[str]:
    if text is None:
        return None
    text = text.strip()
    return text if text else None


def parse_calendar(html: str) -> List[Dict]:
    """
    ForexFactory calendar table ko parse karke list of event dicts return karta hai.
    Har dict: {name, currency, impact, time_str, forecast, previous, actual}
    """
    soup = BeautifulSoup(html, "lxml")
    rows = soup.select("tr.calendar__row")
    events = []
    last_time = None  # ForexFactory sirf pehli row par time dikhata hai, baaki blank hoti hain

    for row in rows:
        currency_el = row.select_one(".calendar__currency")
        event_el = row.select_one(".calendar__event")
        impact_el = row.select_one(".calendar__impact span")
        time_el = row.select_one(".calendar__time")
        forecast_el = row.select_one(".calendar__forecast")
        previous_el = row.select_one(".calendar__previous")
        actual_el = row.select_one(".calendar__actual")

        if not event_el or not currency_el:
            continue

        currency = _clean(currency_el.get_text())
        name = _clean(event_el.get_text())
        if not currency or not name:
            continue

        time_text = _clean(time_el.get_text()) if time_el else None
        if time_text:
            last_time = time_text
        else:
            time_text = last_time

        # impact span ka title attribute me "High Impact Expected" jaisa text hota hai
        impact = "low"
        if impact_el and impact_el.has_attr("title"):
            title = impact_el["title"].lower()
            if "high" in title:
                impact = "high"
            elif "medium" in title:
                impact = "medium"
            elif "low" in title:
                impact = "low"
            elif "holiday" in title:
                impact = "holiday"

        events.append({
            "name": name,
            "currency": currency,
            "impact": impact,
            "time_str": time_text,
            "forecast": _clean(forecast_el.get_text()) if forecast_el else None,
            "previous": _clean(previous_el.get_text()) if previous_el else None,
            "actual": _clean(actual_el.get_text()) if actual_el else None,
        })

    return events


def build_event_key(event: Dict, day: Optional[str] = None) -> str:
    """Deterministic unique key banata hai duplicate-check ke liye."""
    day = day or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    raw = f"{day}|{event['currency']}|{event['name']}|{event.get('time_str')}"
    return re.sub(r"\s+", " ", raw).strip().lower()


def get_today_events() -> List[Dict]:
    html = fetch_calendar_html()
    return parse_calendar(html)


if __name__ == "__main__":
    # Quick console test: python -m app.scrapers.forexfactory
    data = get_today_events()
    print(f"Total events found: {len(data)}\n")
    for e in data[:10]:
        print(f"[{e['impact'].upper():6}] {e['time_str']:>8}  {e['currency']}  {e['name']}"
              f"  F:{e['forecast']}  P:{e['previous']}  A:{e['actual']}")
