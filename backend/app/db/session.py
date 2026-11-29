"""
TrafficSense AI - Database Engine & Session Management
Supports PostgreSQL with transparent SQLite local fallback for zero-friction local execution.
"""
import os
import logging
from pathlib import Path
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.db.base import Base

logger = logging.getLogger("trafficsense.db")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DATA_DIR = WORKSPACE_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOCAL_DB_FILE = DATA_DIR / "trafficsense.db"

# Determine database connection URL
postgres_url = os.getenv("DATABASE_URL") or settings.SQLALCHEMY_DATABASE_URI
# Normalize postgres:// to postgresql:// for SQLAlchemy 1.4+ / 2.0+ compatibility (Render/Heroku/Neon convention)
if postgres_url and postgres_url.startswith("postgres://"):
    postgres_url = postgres_url.replace("postgres://", "postgresql://", 1)

engine = None
active_dialect = "sqlite"

# Try PostgreSQL first if requested and available
should_use_postgres = os.getenv("USE_POSTGRES", "false").lower() in ("true", "1", "t") or bool(os.getenv("DATABASE_URL"))
if should_use_postgres:
    try:
        pg_engine = create_engine(postgres_url, pool_pre_ping=True, connect_args={"connect_timeout": 5})
        with pg_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        engine = pg_engine
        active_dialect = "postgresql"
        logger.info("Connected to PostgreSQL database: %s", settings.POSTGRES_DB)
    except Exception as exc:
        logger.warning(
            "PostgreSQL connection failed (%s). Falling back to local SQLite storage at %s",
            exc,
            LOCAL_DB_FILE,
        )

if engine is None:
    # Default to robust SQLite local engine for seamless local execution
    sqlite_url = f"sqlite:///{LOCAL_DB_FILE.as_posix()}"
    engine = create_engine(
        sqlite_url,
        connect_args={"check_same_thread": False},
    )
    active_dialect = "sqlite"
    logger.info("Database engine initialized: SQLite (%s)", LOCAL_DB_FILE)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency for injecting transactional database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_status() -> dict:
    """Returns database connection telemetry for health diagnostics."""
    status = "connected"
    tables_count = 0
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        tables_count = len(Base.metadata.tables)
    except Exception as exc:
        status = f"error: {exc}"

    return {
        "status": "operational" if status == "connected" else "error",
        "dialect": active_dialect,
        "database_file": str(LOCAL_DB_FILE) if active_dialect == "sqlite" else settings.POSTGRES_DB,
        "tables_registered": tables_count,
    }
