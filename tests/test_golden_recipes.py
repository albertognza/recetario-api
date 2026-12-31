from decimal import Decimal

import pytest
from golden_recipes import load_golden_recipes
from sqlalchemy import func, select

from recetario.models import Ingredient, IngredientPrice, Recipe, RecipeItem

HEADER = (
    "recipe,yield_qty,yield_unit,portions,expected_cost,"
    "type,component,qty,unit,package_price,package_qty,price_date\n"
)


# La leche está en dos recetas del CSV, pero cuenta como un solo ingrediente con un solo precio
@pytest.mark.parametrize(
    ("model", "expected"),
    [(Recipe, 5), (Ingredient, 5), (IngredientPrice, 5), (RecipeItem, 10)],
)
def test_loads_every_row_once(session, golden_recipes, model, expected):
    assert session.scalar(select(func.count()).select_from(model)) == expected


def test_keeps_espresso_values(session, golden_recipes):
    espresso = golden_recipes["espresso"]
    # expire_all() olvida lo que hay en memoria: los valores se vuelven a leer de la base
    session.expire_all()
    assert (espresso.quantity, espresso.unit, espresso.portions) == (Decimal("56"), "ml", 1)

    item = session.scalars(select(RecipeItem).where(RecipeItem.recipe_id == espresso.id)).one()
    assert (item.quantity, item.unit) == (Decimal("18"), "g")

    coffee = session.scalars(select(Ingredient).where(Ingredient.name == "coffee")).one()
    assert item.ingredient_id == coffee.id

    price = session.scalars(
        select(IngredientPrice).where(IngredientPrice.ingredient_id == coffee.id)
    ).one()
    assert (price.price, price.package_qty, price.unit) == (Decimal("479"), Decimal("1000"), "g")


# Tres niveles: latte macchiato -> latte -> espresso
@pytest.mark.parametrize(
    ("recipe", "subrecipe"), [("latte macchiato", "latte"), ("latte", "espresso")]
)
def test_links_subrecipes(session, golden_recipes, recipe, subrecipe):
    subrecipe_ids = session.scalars(
        select(RecipeItem.subrecipe_id).where(
            RecipeItem.recipe_id == golden_recipes[recipe].id,
            RecipeItem.subrecipe_id.is_not(None),
        )
    ).all()

    assert subrecipe_ids == [golden_recipes[subrecipe].id]


# tmp_path es una carpeta temporal de pytest: el CSV con errores no toca el verdadero
def test_rejects_two_prices_for_one_ingredient(session, tmp_path):
    path = tmp_path / "recipes.csv"
    path.write_text(
        HEADER
        + "latte,306,ml,1,0,ingredient,milk,250,ml,49,1500,2026-12-23\n"
        + "cappuccino,306,ml,1,0,ingredient,milk,250,ml,55,1500,2026-12-23\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="milk"):
        load_golden_recipes(session, path)


def test_rejects_unknown_type(session, tmp_path):
    path = tmp_path / "recipes.csv"
    path.write_text(
        HEADER + "latte,306,ml,1,0,topping,milk,250,ml,49,1500,2026-12-23\n", encoding="utf-8"
    )

    with pytest.raises(ValueError, match="topping"):
        load_golden_recipes(session, path)
