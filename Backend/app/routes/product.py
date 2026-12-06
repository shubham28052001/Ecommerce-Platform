from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import admin_required
from app.models.user import User

from app.services.product_service import (
    archive_product,
    create_product,
    get_all_products,
    get_product_by_id,
    update_product,
)

product_bp = Blueprint('product', __name__)

def serialize_product(product):
    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "sku": product.sku,
        "description": product.description,
        "price": str(product.price),
        "compare_at_price": (
            str(product.compare_at_price)
            if product.compare_at_price is not None else None
        ),
        "stock_quantity": product.stock_quantity,
        "brand": product.brand,
        "weight": str(product.weight) if product.weight is not None else None,
        "weight_unit": product.weight_unit,
        "status": product.status,
    }

@product_bp.route('/', methods=['POST'])
@jwt_required()
@admin_required
def add_product():
    
    data = request.get_json()
    
    admin_id = int(get_jwt_identity()) 
    
    product = create_product(data, admin_id)
    
    return jsonify({
        "success": True,
        "message": "Product created successfully",
        "product": {
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "sku": product.sku,
            "price": str(product.price),
            "status": product.status,
        }
    }),201

@product_bp.route('/', methods=['GET'])
@jwt_required()
def get_products():
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    products = get_all_products(user)

    return jsonify({
        "success": True,
        "total_products": len(products),
        "products": [
            serialize_product(product)
            for product in products
        ]
    })

@product_bp.route('/<int:product_id>', methods=['GET'])
@jwt_required()
def get_product(product_id):
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    product = get_product_by_id(user, product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found"
        }), 404

    return jsonify({
        "success": True,
        "product": serialize_product(product)
    })

@product_bp.route('/<int:product_id>', methods=['PATCH'])
@jwt_required()
@admin_required
def edit_product(product_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({
            "success": False,
            "message": "At least one product field is required"
        }), 400

    try:
        product = update_product(product_id, data)
    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Product updated successfully",
        "product": serialize_product(product)
    })

@product_bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_product(product_id):
    product = archive_product(product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Product archived successfully",
        "product": {
            "id": product.id,
            "status": product.status,
        }
    })