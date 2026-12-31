"""Carga las recetas doradas del CSV en la base de pruebas."""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session

from recetario.models import Ingredient, IngredientPrice, Recipe, RecipeItem

GOLDEN_CSV = Path(__file__).parent / "data" / "recipes.csv"


def load_golden_recipes(session: Session, path: Path = GOLDEN_CSV) -> dict[str, Recipe]:
    """Guarda las recetas del CSV y las devuelve por nombre. No calcula ningún costo."""
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    # Primera vuelta: todas las recetas, para que cada subreceta ya tenga id en la segunda
    recipes: dict[str, Recipe] = {}
    for row in rows:
        # Una receta ocupa varias filas del CSV, pero se crea una sola vez
        if row["recipe"] not in recipes:
            recipes[row["recipe"]] = Recipe(
                name=row["recipe"],
                unit=row["yield_unit"],
                quantity=Decimal(row["yield_qty"]),
                portions=int(row["portions"]),
            )
    session.add_all(recipes.values())
    session.flush()

    # Segunda vuelta: los renglones, cada uno con su ingrediente o su subreceta
    prices: dict[str, IngredientPrice] = {}
    for row in rows:
        item = RecipeItem(
            recipe_id=recipes[row["recipe"]].id,
            quantity=Decimal(row["qty"]),
            unit=row["unit"],
        )
        if row["type"] == "ingredient":
            item.ingredient_id = _load_price(session, row, prices).ingredient_id
        elif row["type"] == "subrecipe":
            item.subrecipe_id = recipes[row["component"]].id
        else:
            raise ValueError(f"Tipo desconocido en el CSV: {row['type']}")
        session.add(item)
    session.flush()
    return recipes


def _load_price(
    session: Session, row: dict[str, str], prices: dict[str, IngredientPrice]
) -> IngredientPrice:
    """Guarda el ingrediente y su precio la primera vez; después exige que el precio coincida."""
    name = row["component"]
    values = {
        "price": Decimal(row["package_price"]),
        "package_qty": Decimal(row["package_qty"]),
        # El CSV no trae la unidad del paquete: se usa la del renglón
        "unit": row["unit"],
        "price_date": date.fromisoformat(row["price_date"]),
    }
    if name not in prices:
        ingredient = Ingredient(name=name)
        session.add(ingredient)
        session.flush()
        prices[name] = IngredientPrice(ingredient_id=ingredient.id, **values)
        session.add(prices[name])
    elif any(getattr(prices[name], field) != value for field, value in values.items()):
        raise ValueError(f"El CSV trae dos precios distintos para: {name}")
    return prices[name]
