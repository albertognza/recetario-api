"""Alembic ejecuta este archivo cada vez que corres un comando que usa la base."""

import logging
import os

from alembic import context
from sqlalchemy import create_engine

from recetario.models import Base

# Muestra en la terminal cada migración que se aplica o se revierte
logging.basicConfig()
logging.getLogger("alembic").setLevel(logging.INFO)

# Aquí se conectará el modelo de datos (Base.metadata) cuando exista. Con él,
# "alembic revision --autogenerate" compara el modelo con la base.
target_metadata = Base.metadata

database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise RuntimeError("Falta la variable de entorno DATABASE_URL")

with create_engine(database_url).connect() as connection:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()
