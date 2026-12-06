from app.models.product import Product
from app.extensions import db

def create_product(data,admin_id):
    product = Product(
        created_by=admin_id,
        name=data['name'],
        slug=data['slug'],
        description=data.get('description'),
        sku=data['sku'],
        price=data['price'],
        compare_at_price=data['compare_at_price'],
        stock_quantity=data.get('stock_quantity', 0),
        brand=data.get('brand'),
        weight=data['weight'],
        weight_unit=data.get('weight_unit'),
        status=data.get('status', 'draft')
    )
    
    db.session.add(product)
    db.session.commit()
    return product

def get_all_products(user):
    query = Product.query

    if user.role != 'admin':
        query = query.filter_by(status='active')

    products = query.order_by(Product.created_at.desc()).all()

    return products

def get_product_by_id(user, product_id):
    query = Product.query.filter_by(id=product_id)

    if user.role != 'admin':
        query = query.filter_by(status='active')

    return query.first()

def update_product(product_id, data):
    update_fields = {
        'name',
        'slug',
        'description',
        'sku',
        'price',
        'compare_at_price',
        'stock_quantity',
        'brand',
        'weight',
        'weight_unit',
        'status',
    }
    unsupported_fields = set(data) - update_fields
    if unsupported_fields:
        fields = ', '.join(sorted(unsupported_fields))
        raise ValueError(f"Unsupported product fields: {fields}")

    product = Product.query.filter_by(id=product_id).first()
    if not product:
        return None

    for field in update_fields:
        if field in data:
            setattr(product, field, data[field])

    db.session.commit()
    return product

# delete a Product

def archive_product(product_id):
    product = Product.query.filter_by(id=product_id).first()
    if not product:
        return None

    product.status = 'archived'
    db.session.commit()
    return product