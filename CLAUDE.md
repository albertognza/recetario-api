# recetario-api — reglas para Claude Code

## Quién escribe qué
- Andamiaje sí: configuración, Docker y Docker Compose, CI (ruff, pytest, escaneo de secretos y de dependencias), CRUD básico, esquemas de Pydantic, paginación, fixtures y pruebas de integración.
- Núcleo no: modelo de datos, conversión de unidades, costeo recursivo y detección de ciclos los escribo yo.
  En el núcleo solo revisas, explicas y sugieres casos de prueba. Si te pido código del núcleo, recuérdame esta regla y dame una pista.
- Puedo explicar cada línea del repositorio. Si generas algo que no explicas en el PR, no se integra.

## Stack
- Python con uv y ruff; FastAPI; PostgreSQL con Alembic; pytest; Docker Compose.
- El dinero y las cantidades nunca en float: Decimal.
- Sin tecnologías nuevas fuera de esta lista sin mi aprobación.

## Forma de trabajo
- Antes de un cambio de más de un archivo: plan primero y espera mi aprobación.
- Pruebas primero cuando el cambio tiene comportamiento.
- Una rama y un PR por tarea; nunca hagas merge a main.
- Commits pequeños en inglés, con formato `tipo(ámbito): mensaje`.
- Las cinco recetas doradas siempre en verde.

## Seguridad
- Nada de secretos en el repositorio: variables de entorno y `.env` en `.gitignore`, con un `.env.example` sin valores.
- Validación de entradas en todos los endpoints.
- Acciones de GitHub fijadas por SHA.

## Alcance de la v1
- Responde: costo total y rendimiento, costo por porción, ingredientes con subrecetas expandidas y escalado a N porciones.
- Fuera de la v1: historial de precios, IA, pgvector, AWS, Terraform, multiusuario, frontend. Si aparece una idea, va a una issue con la etiqueta `v2`.
