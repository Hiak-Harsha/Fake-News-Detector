"""
VERIDIAN Database Connection & Session Factory.
Supports SQLite (local file) and PostgreSQL (via DATABASE_URL environment variable).
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./veridian.db")

# Sync Engine (for quick migrations and sync tests)
sync_url = DATABASE_URL
if sync_url.startswith("postgres://"):
    sync_url = sync_url.replace("postgres://", "postgresql://", 1)

sync_engine = create_engine(
    sync_url,
    connect_args={"check_same_thread": False} if sync_url.startswith("sqlite") else {},
    echo=False,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)

Base = declarative_base()

def init_db():
    """Initializes all database tables."""
    Base.metadata.create_all(bind=sync_engine)

def get_db():
    """Dependency for obtaining a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
