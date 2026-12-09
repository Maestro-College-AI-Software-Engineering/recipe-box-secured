"""Business rules for recipes: who may see, create, change and delete what.

Every read and write goes through the ORM session.
"""

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from ..extensions import cache, db
from ..models import Recipe, User
from . import ServiceError


def is_owner_or_admin(user, recipe):
    """Ownership is read through the relationship: the recipe's owner."""
    return user is not None and (
        recipe.owner.id == user["id"] or user["role"] == "admin"
    )


def list_recipes(user):
    """Public recipes for everyone; a logged-in user also sees their own private
    ones; an admin sees everything."""
    query = db.select(Recipe).order_by(Recipe.id)
    if user is None:
        query = query.where(Recipe.is_public == 1)
    elif user["role"] != "admin":
        query = query.where(
            (Recipe.is_public == 1) | Recipe.owner.has(User.id == user["id"])
        )
    return [recipe.to_dict() for recipe in db.session.scalars(query)]


def recipe_stats():
    """An aggregation over the public recipes: per-owner counts and the average
    number of ingredients. It reads every public recipe on every call, which is
    what makes it the expensive read this API caches (see CACHING_NOTES.md)."""
    public = db.session.scalars(
        db.select(Recipe).where(Recipe.is_public == 1).order_by(Recipe.id)
    ).all()
    by_owner = {}
    ingredient_counts = []
    for recipe in public:
        entry = by_owner.setdefault(
            recipe.owner.id, {"user_id": recipe.owner.id, "username": recipe.owner.username, "recipes": 0}
        )
        entry["recipes"] += 1
        ingredient_counts.append(len([i for i in recipe.ingredients.split(",") if i.strip()]))
    average = round(sum(ingredient_counts) / len(ingredient_counts), 1) if ingredient_counts else 0
    return {
        "public_recipes": len(public),
        "average_ingredients": average,
        "by_owner": sorted(by_owner.values(), key=lambda e: (-e["recipes"], e["user_id"])),
        "computed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def _find(recipe_id):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    return recipe


def get_recipe(recipe_id, user):
    recipe = _find(recipe_id)
    if not recipe.is_public:
        if user is None:
            raise ServiceError("authentication required", 401)
        if not is_owner_or_admin(user, recipe):
            raise ServiceError("this recipe is private", 403)
    return recipe.to_dict()


def _servings(data):
    """servings is optional: a positive whole number, or null to clear it."""
    value = data.get("servings")
    if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 1):
        raise ServiceError("servings must be a positive whole number", 400)
    return value


STATS_CACHE_KEY = "recipe_stats"  # the key /recipes/stats is cached under


def _recipes_changed():
    """Any write to recipes makes the cached statistics wrong: clear them now,
    at the moment the data changes, instead of waiting for the timeout."""
    cache.delete(STATS_CACHE_KEY)


def _commit_or_conflict():
    """Make the change permanent; a duplicate title rolls it back as a 409."""
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ServiceError("a recipe with that title already exists", 409)
    _recipes_changed()


def create_recipe(data, user):
    if not data or not data.get("title") or not data.get("ingredients"):
        raise ServiceError("title and ingredients are required", 400)
    owner = db.session.get(User, user["id"])
    if owner is None:
        # The token names a user who no longer exists: the foreign key would refuse the row.
        raise ServiceError("authentication required", 401)
    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        is_public=1 if data.get("is_public", True) else 0,
        servings=_servings(data),
        owner=owner,
    )
    db.session.add(recipe)
    _commit_or_conflict()
    return recipe.to_dict()


def update_recipe(recipe_id, data, user):
    recipe = _find(recipe_id)
    if not is_owner_or_admin(user, recipe):
        raise ServiceError("you can only edit your own recipes", 403)
    if not data:
        raise ServiceError("a JSON body is required", 400)
    changed = False
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            setattr(recipe, column, data[column])
            changed = True
    if "is_public" in data:
        recipe.is_public = 1 if data["is_public"] else 0
        changed = True
    if "servings" in data:
        recipe.servings = _servings(data)
        changed = True
    if not changed:
        raise ServiceError("nothing to update", 400)
    _commit_or_conflict()
    return recipe.to_dict()


def delete_recipe(recipe_id, user):
    recipe = _find(recipe_id)
    if not is_owner_or_admin(user, recipe):
        raise ServiceError("you can only delete your own recipes", 403)
    db.session.delete(recipe)
    db.session.commit()
    _recipes_changed()
