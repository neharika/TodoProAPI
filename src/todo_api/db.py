
import os
import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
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


def enable_sqlite_foreign_keys(database_engine: Engine) -> None:
    """Enable SQLite foreign-key enforcement for every new DBAPI connection."""
    if database_engine.dialect.name != "sqlite":
        return

    @event.listens_for(database_engine, "connect")
    def set_sqlite_foreign_keys(
        dbapi_connection: sqlite3.Connection,
        connection_record: object,
    ) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


enable_sqlite_foreign_keys(engine)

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
