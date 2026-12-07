
from app.extensions import db
from datetime import datetime, timezone


class ProductVariant(db.Model):
    __tablename__ = 'product_variants'

    __table_args__ = (
        db.CheckConstraint(
            'price > 0',
            name='check_variant_price'
        ),
        db.CheckConstraint(
            'stock_quantity >= 0',
            name='check_variant_stock'
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    product_id = db.Column(
        db.Integer,
        db.ForeignKey('products.id'),
        nullable=False
    )

    sku = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    price = db.Column(db.Numeric(10, 2), nullable=False)

    stock_quantity = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    image = db.Column(db.String(255), nullable=True)

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
