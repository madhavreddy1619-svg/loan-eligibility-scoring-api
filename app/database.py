import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# Load environment variables
load_dotenv()


def _database_url() -> str:
    """Pick the database URL.

    DATABASE_URL is optional. Hosts such as Vercel + Neon hand out URLs that
    start with ``postgres://`` or ``postgresql://``; SQLAlchemy needs the
    driver named, so both are rewritten to ``postgresql+psycopg://``.
    With no URL at all the app still runs, on a throwaway SQLite file, so the
    API and its predictions work even before a database is connected.
    """
    url = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or ""
    ).strip()

    if not url:
        tmp_dir = "/tmp" if os.path.isdir("/tmp") else "."
        return f"sqlite:///{tmp_dir}/loan_eligibility.db"

    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]

    return url


# Database connection URL
DATABASE_URL = _database_url()


# Create database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class for database models
Base = declarative_base()


# Dependency for FastAPI routes
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
