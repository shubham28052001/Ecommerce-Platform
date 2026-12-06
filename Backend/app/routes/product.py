from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import admin_required

from app.services.product_service import create_product

product_bp = Blueprint('product', __name__)

@product_bp.route('/products', methods=['POST'])
@jwt_required()
@admin_required
def add_product():
    
    data = request.get_json()
    
    admin_id = get_jwt_identity()  # Get the admin ID from the JWT token
    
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