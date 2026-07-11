"""
FastAPI backend entrypoint.
Run: uvicorn app.main:app --reload
"""
from contextlib import asynccontextmanager
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import get_session, ForexNews, init_db
from app.scheduler import start_scheduler

scheduler_instance = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global scheduler_instance
    init_db()
    scheduler_instance = start_scheduler()
    yield
    if scheduler_instance:
        scheduler_instance.shutdown()


app = FastAPI(title="Forex Alert System", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return FileResponse("static/dashboard.html")


@app.get("/api/health")
def health():
    return {"status": "running", "time": datetime.utcnow().isoformat()}


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/api/forex-news")
def list_forex_news(
    impact: str = Query(None, description="Filter: high, medium, low (comma-separated)"),
    currency: str = Query(None, description="Filter e.g. USD, EUR"),
    limit: int = 50,
):
    session = get_session()
    try:
        q = session.query(ForexNews)
        if impact:
            impacts = [i.strip().lower() for i in impact.split(",")]
            q = q.filter(ForexNews.impact.in_(impacts))
        if currency:
            q = q.filter(ForexNews.currency == currency.upper())
        rows = q.order_by(ForexNews.created_at.desc()).limit(limit).all()
        return [
            {
                "id": r.id,
                "name": r.name,
                "currency": r.currency,
                "impact": r.impact,
                "forecast": r.forecast,
                "previous": r.previous,
                "actual": r.actual,
                "notified_at": r.notified_at.isoformat() if r.notified_at else None,
            }
            for r in rows
        ]
    finally:
        session.close()
