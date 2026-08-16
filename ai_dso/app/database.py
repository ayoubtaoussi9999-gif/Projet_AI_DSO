# ai_dso/app/database.py
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Pointe vers la base du référentiel OT.
_DB_PATH = Path(__file__).resolve().parents[2] / "referentiel-ot" / "data.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{_DB_PATH.as_posix()}")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
