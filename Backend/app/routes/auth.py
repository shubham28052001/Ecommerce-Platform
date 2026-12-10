
from flask import Blueprint, request, jsonify
from app.services.auth_service import register_user, login_user
from app.services.token_service import confirm_verification_token
from app.models.user import User
from app.extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity,create_access_token,get_jwt,decode_token
from app.models.token_blocklist import TokenBlocklist

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({
            "success": False,
            "message": "No input data provided"
        }), 400

    full_name = data.get('full_name')
    email = data.get('email')
    password = data.get('password')
    
    admin_setup_secret = data.get('admin_setup_secret')

    if not full_name or not email or not password:
        return jsonify({
            "success": False,
            "message": "All fields are required"
        }), 400

    result, status_code = register_user(
    full_name,
    email,
    password,
    admin_setup_secret
    )

    if status_code != 201:
        return jsonify(result), status_code

    return jsonify({
    "success": True,
    "message": "Registration successful. Please verify your email.",
    "data": {
        "user": {
            "id": result["user"].id,
            "full_name": result["user"].full_name,
            "email": result["user"].email,
            "role": result["user"].role,
            "is_verified": result["user"].is_verified
        },
        "email_sent": result["email_sent"]
    }
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "No input data provided"
        }), 400

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required"
        }), 400

    result, status_code = login_user(email, password)

    if status_code != 200:
        return jsonify(result), status_code

    user = result["user"]

    return jsonify({
        "success": True,
        "message": "Login successful",
        "data": {
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "phone_number": user.phone_number,
                "profile_image": user.profile_image,
                "role": user.role,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat(),
                "last_login_at": (
                    user.last_login_at.isoformat()
                    if user.last_login_at else None
                )
            },
            "tokens": {
                "access_token": result["access_token"],
                "refresh_token": result["refresh_token"],
                "token_type": "Bearer",
                "expires_in": 3600,
                "refresh_expires_in": 604800
            }
        }
    }), 200

@auth_bp.route('/verify-email/<token>', methods=['GET'])
def verify_email(token):
    email = confirm_verification_token(token)

    if not email:
        return jsonify({
            "success": False,
            "message": "Invalid or expired token"
        }),400

    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }),404

    if user.is_verified:
        return jsonify({
            "success": True,
            "message": "Email already verified"
        }),200

    user.is_verified = True
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Email verified successfully"
    }),200
    
@auth_bp.route('/refresh-token', methods=['POST'])
@jwt_required(refresh=True)

def refresh():
    current_user_id = get_jwt_identity()
    new_access_token = create_access_token(identity=str(current_user_id))
    
    return jsonify({
        "success": True,
        "message": "Access token refreshed successfully",
        "access_token": new_access_token,
        "token_type": "Bearer",
        "expires_in": 3600
    }),200
    

@auth_bp.route('/me',methods=['GET'])
@jwt_required()
def get_current_user():
    current_user_id = get_jwt_identity()

    user = User.query.get(current_user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404
        
    if not user.is_active:
        return jsonify({
            "success": False,
            "message": "Account is inactive"
        }), 403

    return jsonify({
        "success": True,
        "message": "Current user retrieved successfully",
        "data": {
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "phone_number": user.phone_number,
                "profile_image": user.profile_image,
                "role": user.role,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat(),
                "last_login_at": (
                    user.last_login_at.isoformat()
                    if user.last_login_at else None
                )
            }
        }
    }), 200
    
    
    

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    jwt_data = get_jwt()
    current_user_id = get_jwt_identity()

    data = request.get_json(silent=True) or {}
    refresh_token = data.get("refresh_token")

    if not refresh_token:
        return jsonify({
            "success": False,
            "message": "Refresh token is required"
        }), 400

    try:
        refresh_data = decode_token(refresh_token)

        if refresh_data["type"] != "refresh":
            return jsonify({
                "success": False,
                "message": "Invalid refresh token"
            }), 400

        if refresh_data["sub"] != current_user_id:
            return jsonify({
                "success": False,
                "message": "Refresh token does not belong to this user"
            }), 403

        access_block = TokenBlocklist(
            jti=jwt_data["jti"],
            token_type=jwt_data["type"]
        )

        refresh_block = TokenBlocklist(
            jti=refresh_data["jti"],
            token_type=refresh_data["type"]
        )

        db.session.add_all([access_block, refresh_block])
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Successfully logged out. All tokens revoked."
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Invalid or expired refresh token"
        }), 401
    
    
