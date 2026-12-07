
from app.models.product_variant import ProductVariant
from app.models.product import Product
from app.extensions import db


class ProductVariantConflictError(Exception):
    pass


def create_product_variant(product_id, data):

    product = Product.query.filter_by(id=product_id).first()

    if not product:
        raise LookupError("Product not found")

    existing_variant = ProductVariant.query.filter_by(
        sku=data['sku']
    ).first()

    if existing_variant:
        raise ValueError("Variant SKU already exists")

    variant = ProductVariant(
        product_id=product_id,
        sku=data['sku'],
        price=data['price'],
        stock_quantity=data.get('stock_quantity', 0),
        image=data.get('image'),
        is_active=data.get('is_active', True)
    )

    db.session.add(variant)
    db.session.commit()

    return variant


def get_all_product_variants(user, product_id):
    product = Product.query.filter_by(id=product_id).first()
    if not product:
        return None

    if user.role != 'admin' and product.status != 'active':
        return None

    query = ProductVariant.query.filter_by(product_id=product_id)
    if user.role != 'admin':
        query = query.filter_by(is_active=True)

    return query.order_by(ProductVariant.created_at.desc()).all()


def get_product_variant_by_id(user, product_id, variant_id):
    product = Product.query.filter_by(id=product_id).first()
    if not product:
        return None

    if user.role != 'admin' and product.status != 'active':
        return None

    query = ProductVariant.query.filter_by(
        id=variant_id,
        product_id=product_id
    )
    if user.role != 'admin':
        query = query.filter_by(is_active=True)

    return query.first()


def update_product_variant(product_id, variant_id, data):
    update_fields = {
        'sku',
        'price',
        'stock_quantity',
        'image',
        'is_active',
    }
    unsupported_fields = set(data) - update_fields
    if unsupported_fields:
        fields = ', '.join(sorted(unsupported_fields))
        raise ValueError(f"Unsupported variant fields: {fields}")

    variant = ProductVariant.query.filter_by(
        id=variant_id,
        product_id=product_id
    ).first()
    if not variant:
        return None

    if 'sku' in data:
        existing_variant = ProductVariant.query.filter(
            ProductVariant.id != variant_id,
            ProductVariant.sku == data['sku']
        ).first()
        if existing_variant:
            raise ProductVariantConflictError("Variant SKU already exists")

    for field in update_fields:
        if field in data:
            setattr(variant, field, data[field])

    db.session.commit()
    return variant


def archive_product_variant(product_id, variant_id):
    variant = ProductVariant.query.filter_by(
        id=variant_id,
        product_id=product_id
    ).first()
    if not variant:
        return None

    variant.is_active = False
    db.session.commit()
    return variant
