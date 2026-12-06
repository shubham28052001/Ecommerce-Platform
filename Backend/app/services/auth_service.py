from app.models.user import User
from app.extensions import db, bcrypt
from flask_jwt_extended import create_access_token,create_refresh_token
from datetime import datetime, timezone
from app.services.email_service import send_verification_email
from app.services.token_service import generate_verification_token
from flask import url_for
import hmac
from flask import current_app

def register_user(full_name, email, password, admin_setup_secret=None):

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return {
            "success": False,
            "message": "Email already exists"
        }, 400

    # Default role is always customer
    role = "customer"

    # Admin setup logic
    if admin_setup_secret:

        configured_secret = current_app.config.get(
            "ADMIN_SETUP_SECRET"
        )

        existing_admin = User.query.filter_by(role="admin").first()

        if not configured_secret:
            return {
                "success": False,
                "message": "Admin setup secret is not configured"
            }, 403

        if existing_admin:
            return {
                "success": False,
                "message": "Admin account already exists"
            }, 403

        if not hmac.compare_digest(
            str(admin_setup_secret),
            str(configured_secret)
        ):
            return {
                "success": False,
                "message": "Invalid admin setup secret"
            }, 403

        role = "admin"

    hashed_password = bcrypt.generate_password_hash(
        password
    ).decode('utf-8')

    new_user = User(
        full_name=full_name,
        email=email,
        password_hash=hashed_password,
        role=role
    )

    db.session.add(new_user)
    db.session.commit()

    verification_token = generate_verification_token(new_user.email)

    verification_url = url_for(
        'auth.verify_email',
        token=verification_token,
        _external=True
    )

    email_sent = send_verification_email(
        new_user.email,
        verification_url
    )

    return {
        "user": new_user,
        "email_sent": email_sent
    }, 201


def login_user(email, password):
        user = User.query.filter_by(email=email).first()

        if not user:
            return {
                "success": False,
                "message": "Invalid email or password"
            }, 401

        if not bcrypt.check_password_hash(user.password_hash, password):
            return {
                "success": False,
                "message": "Invalid email or password"
            }, 401
        
        if not user.is_verified:
             return {
                "success": False,
                "message": "Please verify your email before logging in."
            }, 403

        if not user.is_active:
            return {
                "success": False,
                "message": "Account is inactive. Please contact support."
            }, 403
        
        user.last_login_at = datetime.now(timezone.utc)
        db.session.commit()
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": refresh_token
        }, 200