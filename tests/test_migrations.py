from datetime import datetime, timezone
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session

from todo_api.db import enable_sqlite_foreign_keys
from todo_api.models import Base, Tag, Todo, User

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APPLICATION_TABLES = {"users", "todos", "tags", "todo_tags"}


def migration_config(database_url: str, monkeypatch) -> Config:
    monkeypatch.setenv("DATABASE_URL", database_url)
    return Config(str(PROJECT_ROOT / "alembic.ini"))


def test_initial_migration_upgrades_and_downgrades_empty_sqlite(
    tmp_path, monkeypatch
):
    database_url = f"sqlite:///{tmp_path / 'fresh.db'}"
    config = migration_config(database_url, monkeypatch)

    command.upgrade(config, "head")
    command.check(config)
    engine = create_engine(database_url)
    assert APPLICATION_TABLES <= set(inspect(engine).get_table_names())
    engine.dispose()

    command.downgrade(config, "base")
    engine = create_engine(database_url)
    assert not (APPLICATION_TABLES & set(inspect(engine).get_table_names()))
    engine.dispose()


def test_initial_downgrade_refuses_to_drop_existing_application_data(
    tmp_path, monkeypatch
):
    database_url = f"sqlite:///{tmp_path / 'populated.db'}"
    config = migration_config(database_url, monkeypatch)
    command.upgrade(config, "head")

    engine = create_engine(database_url)
    enable_sqlite_foreign_keys(engine)
    with Session(engine) as session:
        session.add(User(email="preserved@example.com", password_hash="hash"))
        session.commit()

    with pytest.raises(RuntimeError, match="Refusing to drop the initial schema"):
        command.downgrade(config, "base")

    with Session(engine) as session:
        preserved_user = session.scalar(
            select(User).where(User.email == "preserved@example.com")
        )
        assert preserved_user is not None
    engine.dispose()


def test_stamping_existing_schema_preserves_rows_and_associations(
    tmp_path, monkeypatch
):
    database_url = f"sqlite:///{tmp_path / 'existing.db'}"
    config = migration_config(database_url, monkeypatch)
    engine = create_engine(database_url)
    enable_sqlite_foreign_keys(engine)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        user = User(email="existing@example.com", password_hash="hash")
        session.add(user)
        session.flush()
        todo = Todo(title="Existing task", owner_id=user.id)
        tag = Tag(name="Keep", normalized_name="keep", owner_id=user.id)
        todo.tags.append(tag)
        session.add_all([user, todo, tag])
        session.commit()
        todo_id, tag_id = todo.id, tag.id

    command.stamp(config, "head")

    with Session(engine) as session:
        preserved_todo = session.get(Todo, todo_id)
        assert preserved_todo is not None
        assert preserved_todo.title == "Existing task"
        assert [(item.id, item.name) for item in preserved_todo.tags] == [(tag_id, "Keep")]
    engine.dispose()


def test_initial_migration_generates_postgresql_sql(monkeypatch, capsys):
    config = migration_config(
        "postgresql+psycopg://user:password@localhost/todopro",
        monkeypatch,
    )

    command.upgrade(config, "head", sql=True)
    generated_sql = capsys.readouterr().out

    assert "CREATE TABLE users" in generated_sql
    assert "CREATE TABLE todos" in generated_sql
    assert "CREATE TABLE tags" in generated_sql
    assert "CREATE TABLE todo_tags" in generated_sql
