from itsdangerous import URLSafeTimedSerializer
from flask import current_app


def generate_verification_token(email):
    serializer = URLSafeTimedSerializer(
        current_app.config['SECRET_KEY']
    )

    token = serializer.dumps(
        email,
        salt='email-verification'
    )

    return token


def confirm_verification_token(token, expiration=900):
    serializer = URLSafeTimedSerializer(
        current_app.config['SECRET_KEY']
    )

    try:
        email = serializer.loads(
            token,
            salt='email-verification',
            max_age=expiration
        )

        return email

    except Exception:
        return None