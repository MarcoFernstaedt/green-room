import hashlib
import os
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DB_PATH = os.environ.get("GREEN_ROOM_DB", "briefings.db")
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class BriefingCache(Base):
    __tablename__ = "briefing_cache"
    id = Column(String, primary_key=True)
    person_name = Column(String, nullable=False)
    company_name = Column(String, nullable=False)
    role_hint = Column(String, nullable=True)
    briefing_text = Column(Text, nullable=False)
    audio_path = Column(String, nullable=True)
    sources = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


Base.metadata.create_all(bind=engine)


def make_id(person: str, company: str, role: str | None) -> str:
    key = f"{person.lower().strip()}:{company.lower().strip()}:{(role or '').lower().strip()}"
    return hashlib.sha256(key.encode()).hexdigest()[:32]


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
