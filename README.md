# Forex Alert System — Part 1-4 (ForexFactory + Telegram + Backend)

Ye Step 1 & 2 ka deliverable hai: ForexFactory calendar monitoring +
Telegram notifications, duplicate-check ke sath, FastAPI backend mein.

Instagram part (Part 2) is version mein shamil NAHI hai — wajah README
ke aakhir mein.

## Setup

```bash
cd forex-alert-system
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` file kholein aur fill karein:
1. **TELEGRAM_BOT_TOKEN** — Telegram par `@BotFather` ko message karein,
   `/newbot` command se bot banayein, token copy karein.
2. **TELEGRAM_CHAT_ID** — bot ko `/start` karein, phir browser mein kholein:
   `https://api.telegram.org/bot<TOKEN>/getUpdates` — wahan `chat.id` mil jayegi.

## Test Step 1: ForexFactory scraper (console)

```bash
python -m app.scrapers.forexfactory
```
Aaj ke events console mein print honge (name, currency, impact, forecast,
previous, actual). Agar ye fail ho (0 events ya error), to ForexFactory ne
apna HTML structure change kiya hoga ya Cloudflare block kar raha hoga —
mujhe error bata dena, selectors update kar denge.

## Test Step 2: Telegram bot

```bash
python -m app.notifiers.telegram
```
Aapko Telegram par "✅ Test alert" milna chahiye.

## Run full backend (scraper + scheduler + API combined)

```bash
uvicorn app.main:app --reload --port 8000
```
- Scheduler background mein har 30 sec (configurable via `FF_POLL_INTERVAL`)
  ForexFactory check karega.
- Jab kisi High Impact event ka **actual** value pehli dafa publish hoga,
  turant Telegram par alert aayega.
- Duplicate events dobara notify nahi honge (DB me `event_key` unique hai,
  `actual_notified` flag check hota hai).
- Data dekhne ke liye: `http://localhost:8000/api/forex-news?impact=high`
- **Dashboard**: `http://localhost:8000/` khol lein — live terminal-style view,
  har 30 sec auto-refresh, currency + impact (High/Medium/Low) filters chips
  ke through, newest events sabse upar. Instagram tab disabled dikhega
  (skip kiya gaya hai).

## Filter change karna

`.env` mein `FF_IMPACT_FILTER=high` ko `high,medium` ya `high,medium,low`
kar dein agar medium/low bhi chahiye.

## Database

SQLite file `forex_alerts.db` automatically ban jayegi jab app pehli
dafa chale. Table: `forex_news` (columns: event_key, name, currency,
impact, forecast, previous, actual, actual_notified, notified_at).
`insta_posts` table bhi model mein defined hai, Part 2 approve hone ke
baad use hogi.

---

## ⚠️ Part 2 (Instagram) — abhi shamil nahi

`unusualwhales`, `deitaone01`, `financial.juice` jaise doosron ke public
pages ko instaloader/instagrapi se secondary account bana kar monitor
karna, aur specifically "account restrict na ho" ke liye rate-limits
manage karna — ye Instagram ke Terms of Service ke khilaf hai (unauthorized
automation + ban-evasion). Isliye maine ye part is build mein nahi banaya.

**Legit options agar Instagram monitoring chahiye:**
1. **Manual + fast**: Instagram app mein in 3 accounts ki notifications
   "on" kar dein (bell icon) — official aur turant, koi risk nahi.
2. **Official Graph API**: sirf tab kaam karega agar ye pages aapke khud
   ke connected Business/Creator accounts hon — third-party public pages
   ke liye Instagram ye access nahi deta.
3. **Third-party paid monitoring APIs** (RapidAPI etc.) — inki apni ToS
   hoti hai, khud verify kar lein legal/compliant hai ya nahi apke use-case
   ke liye.

Batayein kaunsa route lena hai — agar option 1 (manual notifications) theek
hai to bas ForexFactory + Telegram hi kaafi hai jo abhi ready hai. Agar
option 3 chahiye to us API ka naam batayein, main integration bana dunga.
