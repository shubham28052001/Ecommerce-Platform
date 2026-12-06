
from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.models.user import User

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):

        user_id = get_jwt_identity()

        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            return jsonify({
                "success": False,
                "message": "Invalid user identity"
            }), 401

        user = User.query.filter_by(id=user_id).first()

        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404

        if user.role != "admin":
            return jsonify({
                "success": False,
                "message": "Admin access required"
            }), 403

        return fn(*args, **kwargs)

    return wrapper
