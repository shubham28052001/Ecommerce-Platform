from app.extensions import db
from datetime import datetime,timezone

class Product(db.Model):
    __tablename__ = 'products'
    
    __table_args__ = (
    db.CheckConstraint(
        'price > 0',
        name='check_product_price'
    ),
    db.CheckConstraint(
        'compare_at_price IS NULL OR compare_at_price >= price',
        name='check_compare_at_price'
    ),
    db.CheckConstraint(
        'stock_quantity >= 0',
        name='check_stock_quantity'
    ),
    db.CheckConstraint(
        'weight IS NULL OR weight > 0',
        name='check_product_weight'
    ),
    db.CheckConstraint(
        "status IN ('draft', 'active', 'archived')",
        name='check_product_status'
    ),
)
    
    id = db.Column(db.Integer, primary_key=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    sku = db.Column(db.String(100), unique=True, nullable=False)
    
    price = db.Column(db.Numeric(10, 2), nullable=False)
    compare_at_price = db.Column(db.Numeric(10, 2), nullable=True)
    
    
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    
    brand = db.Column(db.String(100), nullable=True)
    weight = db.Column(db.Numeric(10, 2), nullable=True)
    weight_unit = db.Column(db.String(10), nullable=True)
    
    status = db.Column(db.String(20), nullable=False, default='draft') 
    
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), 
                           onupdate=lambda: datetime.now(timezone.utc))
    
    category_id = db.Column(
    db.Integer,
    db.ForeignKey('categories.id'),
    nullable=True
    )
    
    variants = db.relationship(
    'ProductVariant',
    backref='product',
    lazy=True,
    cascade='all, delete-orphan'
    )