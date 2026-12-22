FROM python:3.12-slim

# uv se copia ya compilado desde su imagen oficial
COPY --from=astral/uv:0.14.0 /uv /bin/uv

WORKDIR /app

# Primero solo las dependencias: si no cambian, Docker reutiliza esta capa
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project

# Después el código, que cambia más seguido
COPY alembic.ini ./
COPY migrations ./migrations
COPY src ./src
RUN uv sync --locked --no-dev

# Los comandos instalados en .venv quedan disponibles sin escribir "uv run"
ENV PATH="/app/.venv/bin:$PATH"

# La API no corre como root
RUN useradd --create-home app
USER app

CMD ["uvicorn", "recetario.main:app", "--host", "0.0.0.0", "--port", "8000"]
