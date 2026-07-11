"""
Background scheduler: har FF_POLL_INTERVAL seconds (default 30) par
ForexFactory calendar check karta hai, naye/updated "actual" values
par duplicate-check ke sath Telegram alert bhejta hai.
"""
import os
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import get_session, ForexNews, init_db
from app.scrapers.forexfactory import get_today_events, build_event_key
from app.notifiers.telegram import send_message, format_forex_alert

IMPACT_FILTER = set(
    i.strip().lower() for i in os.getenv("FF_IMPACT_FILTER", "high").split(",") if i.strip()
)
POLL_INTERVAL = int(os.getenv("FF_POLL_INTERVAL", "30"))


def check_forexfactory():
    """Ek poll cycle: calendar fetch -> parse -> DB compare -> notify."""
    try:
        events = get_today_events()
    except Exception as e:
        print(f"[scheduler] ForexFactory fetch failed: {e}")
        return

    session = get_session()
    try:
        for event in events:
            if event["impact"] not in IMPACT_FILTER and event["impact"] != "high":
                # High hamesha priority filter me consider hota hai; baaki user's
                # FF_IMPACT_FILTER se control hota hai
                if event["impact"] not in IMPACT_FILTER:
                    continue

            key = build_event_key(event)
            row = session.query(ForexNews).filter_by(event_key=key).first()

            if row is None:
                # Naya event — DB me insert karo (abhi actual nahi aaya ho sakta)
                row = ForexNews(
                    event_key=key,
                    name=event["name"],
                    currency=event["currency"],
                    impact=event["impact"],
                    forecast=event.get("forecast"),
                    previous=event.get("previous"),
                    actual=event.get("actual"),
                )
                session.add(row)
                session.commit()

            # Duplicate-check: sirf tab notify karo jab actual value pehli dafa aaye
            has_new_actual = event.get("actual") and not row.actual_notified
            actual_changed = event.get("actual") and event.get("actual") != row.actual

            if has_new_actual or (row.actual and actual_changed and not row.actual_notified):
                row.actual = event.get("actual")
                row.forecast = event.get("forecast") or row.forecast
                row.previous = event.get("previous") or row.previous
                row.actual_notified = True
                row.notified_at = datetime.now(timezone.utc)
                session.commit()

                text = format_forex_alert(event)
                sent = send_message(text)
                print(f"[scheduler] Notified: {event['currency']} {event['name']} -> sent={sent}")
            else:
                # Forecast/previous update ho sakta hai bina actual ke — silently sync karo
                if row.actual != event.get("actual") and not event.get("actual"):
                    pass
                row.forecast = event.get("forecast") or row.forecast
                row.previous = event.get("previous") or row.previous
                session.commit()
    finally:
        session.close()


def start_scheduler() -> BackgroundScheduler:
    init_db()
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(check_forexfactory, "interval", seconds=POLL_INTERVAL, id="ff_poll",
                       max_instances=1, coalesce=True)
    scheduler.start()
    print(f"[scheduler] Started. Polling ForexFactory every {POLL_INTERVAL}s. "
          f"Impact filter: {IMPACT_FILTER}")
    return scheduler
