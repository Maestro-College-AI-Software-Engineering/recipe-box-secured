"""Business rules for recipes: who may see, create, change and delete what.

Reads (the list and the single-recipe lookup) go through the ORM; create,
update and delete still use the hand-written queries in models.py until Lesson 3.
"""
"""Business rules for recipes: who may see, create, change and delete what."""
from sqlalchemy.exc import IntegrityError

from .. import models
from ..extensions import db
from ..models import Recipe
from . import ServiceError

def is_owner_or_admin(user, recipe):
    return user is not None and (
        user["id"] == recipe["user_id"] or user["role"] == "admin"
    )


def list_recipes(user):
    """Public recipes for everyone; a logged-in user also sees their own private
    ones; an admin sees everything."""
    query = db.select(Recipe).order_by(Recipe.id)
    if user is None:
        query = query.where(Recipe.is_public == 1)
    elif user["role"] != "admin":
        query = query.where((Recipe.is_public == 1) | (Recipe.user_id == user["id"]))
    return [recipe.to_dict() for recipe in db.session.scalars(query)]


def get_recipe(recipe_id, user):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    if not recipe.is_public:
        if user is None:
            raise ServiceError("authentication required", 401)
        if not is_owner_or_admin(user, recipe.to_dict()):
            raise ServiceError("this recipe is private", 403)
    return recipe.to_dict()


def create_recipe(data, user):
    if not data or not data.get("title") or not data.get("ingredients"):
        raise ServiceError("title and ingredients are required", 400)
    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        is_public=1 if data.get("is_public", True) else 0,
        user_id=user["id"],
    )
    db.session.add(recipe)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ServiceError("a recipe with that title already exists", 409)
    return recipe.to_dict()


def update_recipe(recipe_id, data, user):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    if not is_owner_or_admin(user, recipe.to_dict()):
        raise ServiceError("you can only edit your own recipes", 403)
    if not data:
        raise ServiceError("a JSON body is required", 400)
    changes = {}
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            changes[column] = data[column]
    if "is_public" in data:
        changes["is_public"] = 1 if data["is_public"] else 0
    if not changes:
        raise ServiceError("nothing to update", 400)
    for column, value in changes.items():
        setattr(recipe, column, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ServiceError("a recipe with that title already exists", 409)
    return recipe.to_dict()

def delete_recipe(recipe_id, user):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    if not is_owner_or_admin(user, recipe.to_dict()):
        raise ServiceError("you can only delete your own recipes", 403)
    db.session.delete(recipe)
    db.session.commit()