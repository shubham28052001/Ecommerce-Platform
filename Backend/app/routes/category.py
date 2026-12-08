from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.models.user import User
from app.services.category_service import (
    CategoryConflictError,
    CategoryParentNotFoundError,
    archive_category,
    create_category,
    get_all_categories,
    get_category_by_id,
    update_category,
)
from app.utils.decorators import admin_required

category_bp = Blueprint('category', __name__)


def serialize_category(category):
    return {
        "id": category.id,
        "name": category.name,
        "slug": category.slug,
        "description": category.description,
        "image": category.image,
        "parent_id": category.parent_id,
        "is_active": category.is_active,
    }


@category_bp.route('/', methods=['GET'])
@jwt_required()
def list_categories():
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    categories = get_all_categories(user)
    return jsonify({
        "success": True,
        "total_categories": len(categories),
        "categories": [serialize_category(category) for category in categories]
    })


@category_bp.route('/<int:category_id>', methods=['GET'])
@jwt_required()
def get_category(category_id):
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    category = get_category_by_id(user, category_id)
    if not category:
        return jsonify({
            "success": False,
            "message": "Category not found"
        }), 404

    return jsonify({
        "success": True,
        "category": serialize_category(category)
    })


@category_bp.route('/', methods=['POST'])
@jwt_required()
@admin_required
def add_category():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "A JSON object is required"
        }), 400

    allowed_fields = {
        'name',
        'slug',
        'description',
        'image',
        'parent_id',
        'is_active',
    }
    unsupported_fields = set(data) - allowed_fields
    if unsupported_fields:
        return jsonify({
            "success": False,
            "message": "Unsupported category fields",
            "fields": sorted(unsupported_fields)
        }), 400

    if (
        not isinstance(data.get('name'), str)
        or not data['name'].strip()
        or not isinstance(data.get('slug'), str)
        or not data['slug'].strip()
    ):
        return jsonify({
            "success": False,
            "message": "Category name and slug are required"
        }), 400

    parent_id = data.get('parent_id')
    if parent_id is not None and (
        isinstance(parent_id, bool)
        or not isinstance(parent_id, int)
        or parent_id <= 0
    ):
        return jsonify({
            "success": False,
            "message": "parent_id must be a positive integer or null"
        }), 400

    if 'is_active' in data and not isinstance(data['is_active'], bool):
        return jsonify({
            "success": False,
            "message": "is_active must be a boolean"
        }), 400

    try:
        category = create_category(data)
    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 409
    except LookupError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 404

    return jsonify({
        "success": True,
        "message": "Category created successfully",
        "category": serialize_category(category)
    }), 201


@category_bp.route('/<int:category_id>', methods=['PATCH'])
@jwt_required()
@admin_required
def edit_category(category_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({
            "success": False,
            "message": "At least one category field is required"
        }), 400

    if 'name' in data and (
        not isinstance(data['name'], str) or not data['name'].strip()
    ):
        return jsonify({
            "success": False,
            "message": "Category name must be a non-empty string"
        }), 400

    if 'slug' in data and (
        not isinstance(data['slug'], str) or not data['slug'].strip()
    ):
        return jsonify({
            "success": False,
            "message": "Category slug must be a non-empty string"
        }), 400

    parent_id = data.get('parent_id')
    if parent_id is not None and (
        isinstance(parent_id, bool)
        or not isinstance(parent_id, int)
        or parent_id <= 0
    ):
        return jsonify({
            "success": False,
            "message": "parent_id must be a positive integer or null"
        }), 400

    if 'is_active' in data and not isinstance(data['is_active'], bool):
        return jsonify({
            "success": False,
            "message": "is_active must be a boolean"
        }), 400

    for field in ('description', 'image'):
        if field in data and data[field] is not None and not isinstance(data[field], str):
            return jsonify({
                "success": False,
                "message": f"{field} must be a string or null"
            }), 400

    try:
        category = update_category(category_id, data)
    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400
    except CategoryConflictError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 409
    except CategoryParentNotFoundError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 404

    if not category:
        return jsonify({
            "success": False,
            "message": "Category not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Category updated successfully",
        "category": serialize_category(category)
    })


@category_bp.route('/<int:category_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_category(category_id):

    try:
        category = archive_category(category_id)

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 409

    if not category:
        return jsonify({
            "success": False,
            "message": "Category not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Category archived successfully",
        "category": serialize_category(category)
    })
