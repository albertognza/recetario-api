# recetario-api

API para costear recetas con subrecetas: costo total y rendimiento, costo por porción,
ingredientes con subrecetas expandidas y escalado a N porciones. El dinero y las cantidades
se manejan con `Decimal`, nunca con `float`.

## Requisitos

- Python 3.12 o superior
- [uv](https://docs.astral.sh/uv/)
- Docker con Docker Compose

## Levantar la API y la base

Copia `.env.example` a `.env` y llena los tres valores. Después:

```bash
docker compose up --build    # API en http://127.0.0.1:8000/docs
docker compose down          # apaga; los datos se conservan
```

## Migraciones

Con el stack levantado, en otra terminal:

```bash
docker compose exec api alembic upgrade head     # aplica las migraciones pendientes
docker compose exec api alembic downgrade base   # las revierte todas
```

## Uso

```bash
uv sync                 # crea .venv e instala dependencias
uv run pytest           # pruebas
uv run ruff check .     # lint
uv run ruff format .    # formato
```

## Estado

Sprint 1 · Cimientos (21 dic 2026 a 3 ene 2027): andamiaje, modelo de datos y migraciones.
