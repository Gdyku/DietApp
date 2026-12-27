from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import (
    Ingredient,
    IngredientSource,
    IngredientTranslation,
    Recipe,
    RecipeIngredient,
)


def make_ingredient(slug: str, name: str, kcal: str) -> Ingredient:
    ingredient = Ingredient(
        slug=slug,
        source=IngredientSource.MANUAL,
        kcal=Decimal(kcal),
        protein_g=Decimal("10"),
        fat_g=Decimal("5"),
        carbs_g=Decimal("50"),
    )
    ingredient.translations.append(IngredientTranslation(locale="pl", name=name))
    return ingredient


def test_recipe_with_ingredients_is_saved_and_loaded(db):
    oats = make_ingredient("platki-owsiane", "Płatki owsiane", "379")
    milk = make_ingredient("mleko-2", "Mleko 2%", "50")

    recipe = Recipe(slug="owsianka")
    recipe.ingredients.append(RecipeIngredient(ingredient=oats, grams=Decimal("60"), position=1))
    recipe.ingredients.append(RecipeIngredient(ingredient=milk, grams=Decimal("250"), position=2))
    db.add(recipe)
    db.commit()
    db.expunge_all()  # czyści pamięć sesji, żeby odczyt naprawdę poszedł do bazy

    loaded = db.scalars(select(Recipe).where(Recipe.slug == "owsianka")).one()

    assert len(loaded.ingredients) == 2
    assert loaded.ingredients[0].grams == Decimal("60")
    assert loaded.ingredients[0].ingredient.translations[0].name == "Płatki owsiane"
    assert loaded.servings == 1  # wartość domyślna


def test_recipe_ingredient_with_zero_grams_is_rejected(db):
    recipe = Recipe(slug="zly-przepis")
    recipe.ingredients.append(
        RecipeIngredient(ingredient=make_ingredient("sol", "Sól", "0"), grams=Decimal("0"))
    )
    db.add(recipe)

    with pytest.raises(IntegrityError):
        db.flush()
