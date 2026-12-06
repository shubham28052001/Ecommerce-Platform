from flask import Blueprint, jsonify
from sqlalchemy import text
from app.extensions import db
from app.services.email_service import send_email

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "success": True,
        "message": "API is healthy",
    }),200

@health_bp.route('/db-health', methods=['GET'])
def db_health_check():
    try:
        db.session.execute(text('SELECT 1'))
        return jsonify({
            "success": True,
            "message": "Database connection is healthy",
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Database connection failed: {str(e)}"
        }),500


@health_bp.route('/test-email', methods=['GET'])
def test_Email():
    try:
        success= send_email(
            to="shubhamsanodiya2805@gmail.com",
            subject="Test Email",
            body="This is a test email from the Flask application."
        )

        if(success):
            return jsonify({
                "success": True,
                "message": "Email sent successfully",
            }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Email sending failed: {str(e)}"
        }),500