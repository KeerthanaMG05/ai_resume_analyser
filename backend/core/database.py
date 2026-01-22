"""Database connections and session management."""

from typing import Generator

from pymongo import MongoClient
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from core.config import settings


Base = declarative_base()

engine = create_engine(settings.database_url, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from models import analysis_model, job_model, payment_model, resume_model, subscription, user_model  # noqa: F401

    Base.metadata.create_all(bind=engine)


mongo_client: MongoClient | None = None


def get_mongo_client() -> MongoClient:
    global mongo_client
    if mongo_client is None:
        mongo_client = MongoClient(settings.mongo_uri)
    return mongo_client

