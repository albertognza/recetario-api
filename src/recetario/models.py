from datetime import date
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Registrar todas las tablas; Alembic la leera despues"""


class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


class IngredientPrice(Base):
    __tablename__ = "ingredient_prices"

    id: Mapped[int] = mapped_column(primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"))
    price: Mapped[Decimal] = mapped_column(Numeric(9, 2))
    package_qty: Mapped[Decimal] = mapped_column(Numeric(9, 2))
    unit: Mapped[str] = mapped_column(String(10))
    price_date: Mapped[date] = mapped_column()


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    unit: Mapped[str] = mapped_column(String(10))
    quantity: Mapped[Decimal] = mapped_column(Numeric(9, 2))
    portions: Mapped[int] = mapped_column()


class RecipeItem(Base):
    __tablename__ = "recipe_items"

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(ingredient_id, subrecipe_id) = 1", name="ck_recipe_items_one_component"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id"))
    quantity: Mapped[Decimal] = mapped_column(Numeric(9, 2))
    ingredient_id: Mapped[int | None] = mapped_column(ForeignKey("ingredients.id"))
    subrecipe_id: Mapped[int | None] = mapped_column(ForeignKey("recipes.id"))
    unit: Mapped[str] = mapped_column(String(10))
