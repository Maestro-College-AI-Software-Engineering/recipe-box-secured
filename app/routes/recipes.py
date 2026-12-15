from flask import Blueprint, g, jsonify, request

from ..errors import ServiceError
from ..middleware import login_required
from ..models import Recipe, db
from ..services import recipe_service
from sqlalchemy.exc import IntegrityError

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("")
def list_recipes():
    return jsonify(recipe_service.list_recipes(g.current_user))


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    return jsonify(recipe_service.get_recipe(recipe_id, g.current_user))


@recipes_bp.post("")
@login_required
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


@recipes_bp.patch("/<int:recipe_id>")
@login_required
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    return jsonify(recipe_service.update_recipe(recipe_id, data, g.current_user))


@recipes_bp.delete("/<int:recipe_id>")
@login_required
def delete_recipe(recipe_id):
    recipe_service.delete_recipe(recipe_id, g.current_user)
    return "", 204
