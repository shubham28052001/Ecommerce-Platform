
from app.extensions import db
from datetime import datetime, timezone


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
        index=True
    )

    phone_number = db.Column(
        db.String(15),
        unique=True,
        nullable=True
    )

    password_hash = db.Column(db.String(200), nullable=False)

    profile_image = db.Column(db.String(255), nullable=True)

    role = db.Column(
        db.String(50),
        nullable=False,
        default='customer'
    )

    is_active = db.Column(db.Boolean, default=True, nullable=False)

    is_verified = db.Column(db.Boolean, default=False, nullable=False)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    last_login_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )
    
    products = db.relationship(
        'Product',
        backref='creator',
        lazy=True
    )
    
    
