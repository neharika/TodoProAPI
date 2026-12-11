from unittest.mock import Mock

import pytest

from todo_api import db


def test_get_db_yields_session_and_closes_on_finalization(monkeypatch):
    session = Mock()
    monkeypatch.setattr(db, "SessionLocal", lambda: session)

    dependency = db.get_db()

    assert next(dependency) is session
    dependency.close()

    session.close.assert_called_once_with()


def test_get_db_closes_session_when_consumer_raises(monkeypatch):
    session = Mock()
    monkeypatch.setattr(db, "SessionLocal", lambda: session)

    dependency = db.get_db()
    assert next(dependency) is session

    with pytest.raises(RuntimeError, match="consumer failed"):
        dependency.throw(RuntimeError("consumer failed"))

    session.close.assert_called_once_with()
