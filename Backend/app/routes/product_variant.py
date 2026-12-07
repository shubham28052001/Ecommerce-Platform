
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.models.user import User
from app.services.product_variant_service import (
    ProductVariantConflictError,
    archive_product_variant,
    create_product_variant,
    get_all_product_variants,
    get_product_variant_by_id,
    update_product_variant,
)
from app.utils.decorators import admin_required

product_variant_bp = Blueprint('product_variant', __name__)


def serialize_variant(variant):
    return {
        "id": variant.id,
        "product_id": variant.product_id,
        "sku": variant.sku,
        "price": str(variant.price),
        "stock_quantity": variant.stock_quantity,
        "image": variant.image,
        "is_active": variant.is_active
    }


@product_variant_bp.route('/<int:product_id>/variants', methods=['GET'])
@product_variant_bp.route('/<int:product_id>/variants/', methods=['GET'])
@jwt_required()
def get_product_variants(product_id):
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    variants = get_all_product_variants(user, product_id)
    if variants is None:
        return jsonify({
            "success": False,
            "message": "Product not found or not accessible"
        }), 404

    return jsonify({
        "success": True,
        "total_variants": len(variants),
        "variants": [serialize_variant(variant) for variant in variants]
    })


@product_variant_bp.route('/<int:product_id>/variants/<int:variant_id>', methods=['GET'])
@jwt_required()
def get_product_variant(product_id, variant_id):
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    variant = get_product_variant_by_id(user, product_id, variant_id)
    if not variant:
        return jsonify({
            "success": False,
            "message": "Product variant not found"
        }), 404

    return jsonify({
        "success": True,
        "variant": serialize_variant(variant)
    })


@product_variant_bp.route('/<int:product_id>/variants', methods=['POST'])
@product_variant_bp.route('/<int:product_id>/variants/', methods=['POST'])
@jwt_required()
@admin_required
def add_product_variant(product_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid JSON data"
        }), 400

    if not data.get('sku') or data.get('price') is None:
        return jsonify({
            "success": False,
            "message": "SKU and price are required"
        }), 400

    try:
        variant = create_product_variant(product_id, data)

        return jsonify({
            "success": True,
            "message": "Product variant created successfully",
            "variant": serialize_variant(variant)
        }), 201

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


@product_variant_bp.route(
    '/<int:product_id>/variants/<int:variant_id>',
    methods=['PATCH']
)
@jwt_required()
@admin_required
def edit_product_variant(product_id, variant_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({
            "success": False,
            "message": "At least one variant field is required"
        }), 400

    allowed_fields = {
        'sku',
        'price',
        'stock_quantity',
        'image',
        'is_active',
    }
    unsupported_fields = set(data) - allowed_fields
    if unsupported_fields:
        return jsonify({
            "success": False,
            "message": "Unsupported variant fields",
            "fields": sorted(unsupported_fields)
        }), 400

    if 'sku' in data and (
        not isinstance(data['sku'], str) or not data['sku'].strip()
    ):
        return jsonify({
            "success": False,
            "message": "SKU must be a non-empty string"
        }), 400

    if 'price' in data:
        price = data['price']
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            return jsonify({
                "success": False,
                "message": "price must be a positive number"
            }), 400
        if price <= 0:
            return jsonify({
                "success": False,
                "message": "price must be a positive number"
            }), 400

    if 'stock_quantity' in data:
        stock_quantity = data['stock_quantity']
        if (
            isinstance(stock_quantity, bool)
            or not isinstance(stock_quantity, int)
            or stock_quantity < 0
        ):
            return jsonify({
                "success": False,
                "message": "stock_quantity must be a non-negative integer"
            }), 400

    if 'image' in data and data['image'] is not None and not isinstance(data['image'], str):
        return jsonify({
            "success": False,
            "message": "image must be a string or null"
        }), 400

    if 'is_active' in data and not isinstance(data['is_active'], bool):
        return jsonify({
            "success": False,
            "message": "is_active must be a boolean"
        }), 400

    try:
        variant = update_product_variant(product_id, variant_id, data)
    except ProductVariantConflictError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 409
    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    if not variant:
        return jsonify({
            "success": False,
            "message": "Product variant not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Product variant updated successfully",
        "variant": serialize_variant(variant)
    })


@product_variant_bp.route(
    '/<int:product_id>/variants/<int:variant_id>',
    methods=['DELETE']
)
@jwt_required()
@admin_required
def delete_product_variant(product_id, variant_id):
    variant = archive_product_variant(product_id, variant_id)
    if not variant:
        return jsonify({
            "success": False,
            "message": "Product variant not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Product variant archived successfully",
        "variant": serialize_variant(variant)
    })
