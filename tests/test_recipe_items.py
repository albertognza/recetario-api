from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from recetario.models import Ingredient, Recipe, RecipeItem


# Caso 1: ningún componente => la base lo rechaza
def test_rejects_item_without_ingredient_or_subrecipe(session):
    # Crea el recipe Capuccino con unit,quantity y portions
    recipe = Recipe(name="Cappuccino", unit="ml", quantity=Decimal("306"), portions=1)
    # registra en la memoria de SQLAlchemy
    session.add(recipe)
    # Preparar: flush() manda la receta a la base, y así recibe su id
    session.flush()

    # Crear: el renglón pertenece a la receta, pero no dice qué componente lleva
    item = RecipeItem(
        recipe_id=recipe.id,
        ingredient_id=None,
        subrecipe_id=None,
        quantity=Decimal("56"),
        unit="ml",
    )
    session.add(item)

    # Comprobar: la prueba pasa solo si la base da este error, y por esta regla
    with pytest.raises(IntegrityError, match="ck_recipe_items_one_component"):
        session.flush()


# Caso 2: los dos componentes a la vez -> la base lo rechaza
def test_rejects_item_with_ingredient_and_subrecipe(session):
    # Preparar: el espresso también es una receta; aquí se usa como subreceta
    recipe = Recipe(name="Cappuccino", unit="ml", quantity=Decimal("306"), portions=1)
    sub_recipe = Recipe(name="Espresso", unit="ml", quantity=Decimal("56"), portions=1)
    ingredient = Ingredient(name="Milk")
    session.add_all([recipe, sub_recipe, ingredient])
    session.flush()

    # Crear: el renglón llena las dos columnas, y solo se permite una
    item = RecipeItem(
        recipe_id=recipe.id,
        ingredient_id=ingredient.id,
        subrecipe_id=sub_recipe.id,
        quantity=Decimal("56"),
        unit="ml",
    )
    session.add(item)

    # Comprobar: mismo error que en el caso 1
    with pytest.raises(IntegrityError, match="ck_recipe_items_one_component"):
        session.flush()


# Caso 3: solo ingrediente -> la base lo acepta
def test_accepts_item_with_only_ingredient(session):
    # Preparar
    recipe = Recipe(name="Cappuccino", unit="ml", quantity=Decimal("306"), portions=1)
    ingredient = Ingredient(name="Milk")
    session.add_all([recipe, ingredient])
    session.flush()

    # Crear: 250 ml de leche para el cappuccino
    item = RecipeItem(
        recipe_id=recipe.id,
        ingredient_id=ingredient.id,
        subrecipe_id=None,
        quantity=Decimal("250"),
        unit="ml",
    )
    session.add(item)

    # Comprobar: si la base lo rechazara, flush() fallaría; si lo acepta, le asigna un id
    session.flush()
    assert item.id is not None


# Caso 4: solo subreceta -> la base lo acepta
def test_accepts_item_with_only_subrecipe(session):
    recipe = Recipe(name="Cappuccino", unit="ml", quantity=Decimal("306"), portions=1)
    subrecipe = Recipe(name="Espresso", unit="ml", quantity=Decimal("56"), portions=1)
    session.add_all([recipe, subrecipe])
    session.flush()

    item = RecipeItem(
        recipe_id=recipe.id,
        ingredient_id=None,
        subrecipe_id=subrecipe.id,
        quantity=Decimal("56"),
        unit="ml",
    )
    session.add(item)
    session.flush()
    assert item.id is not None
