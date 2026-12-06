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