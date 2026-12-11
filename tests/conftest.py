
from collections.abc import Iterator

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from todo_api.db import enable_sqlite_foreign_keys, get_db
from todo_api.main import app
from todo_api.models import Base


@pytest.fixture
def sqlite_engine() -> Iterator[Engine]:
    """Provide an isolated SQLite engine with foreign keys enforced."""
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    enable_sqlite_foreign_keys(test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield test_engine
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def client(sqlite_engine: Engine) -> Iterator[TestClient]:
    """Provide an isolated test database and API client."""

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=sqlite_engine,
    )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
