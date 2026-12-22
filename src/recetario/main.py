"""Punto de entrada de la API."""

from fastapi import FastAPI

app = FastAPI(title="recetario-api")


@app.get("/health")
def health() -> dict[str, str]:
    """Confirma que el proceso de la API responde. No consulta la base."""
    return {"status": "ok"}
