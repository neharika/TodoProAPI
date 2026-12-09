
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./todo.db",
)

# SQLite requires this setting for FastAPI's request handling.
connect_args = (
    {"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)

# Engine manages the database connection pool.
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
)

# Creates individual database sessions.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db():
    """Provide a database session to an API request."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
