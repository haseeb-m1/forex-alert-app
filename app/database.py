"""
Database setup + models.
2 tables: forex_news, insta_posts (Instagram table abhi reserved hai,
Part 2 approve hone ke baad use hoga).
"""
import os
from datetime import datetime, timezone

from sqlalchemy import create_engine, Column, String, Integer, DateTime, Boolean, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./forex_alerts.db")

# SQLite ke liye check_same_thread=False chahiye (multi-thread scheduler ke liye)
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class ForexNews(Base):
    __tablename__ = "forex_news"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # ForexFactory par har event ka koi fixed numeric id nahi hota (public page se),
    # isliye hum ek deterministic composite key banate hain: date+time+currency+event name
    event_key = Column(String(300), unique=True, index=True, nullable=False)

    name = Column(String(255), nullable=False)
    currency = Column(String(10), nullable=False)
    impact = Column(String(20), nullable=False)  # high / medium / low
    event_time = Column(DateTime, nullable=True)  # actual scheduled datetime (UTC)

    forecast = Column(String(50), nullable=True)
    previous = Column(String(50), nullable=True)
    actual = Column(String(50), nullable=True)

    actual_notified = Column(Boolean, default=False)  # actual value ka alert bheja ya nahi
    upcoming_notified = Column(Boolean, default=False)  # "upcoming high-impact event" alert (optional)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    notified_at = Column(DateTime, nullable=True)


class InstaPost(Base):
    __tablename__ = "insta_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(String(100), unique=True, index=True, nullable=False)  # shortcode
    account_name = Column(String(100), nullable=False)
    caption = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    posted_at = Column(DateTime, nullable=True)
    notified_at = Column(DateTime, nullable=True)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_session():
    return SessionLocal()
