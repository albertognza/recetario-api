"""Fixtures compartidas: pytest las entrega a las pruebas que las piden por nombre."""

import os
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """Aplica las migraciones una sola vez y entrega el acceso a la base."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.skip("Falta DATABASE_URL: levanta la base de pruebas (ver README)")
    command.upgrade(Config("alembic.ini"), "head")
    engine = create_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """Una sesión por prueba; al terminar se deshace todo lo que guardó."""
    with Session(engine) as session:
        yield session
        session.rollback()
