from app.models.category import Category
from app.extensions import db


class CategoryConflictError(Exception):
    pass


class CategoryParentNotFoundError(Exception):
    pass


def create_category(data):
    if (
        Category.query.filter_by(name=data['name']).first()
        or Category.query.filter_by(slug=data['slug']).first()
    ):
        raise ValueError("Category name or slug already exists")

    parent_id = data.get('parent_id')
    if parent_id is not None and not Category.query.filter_by(id=parent_id).first():
        raise LookupError("Parent category not found")

    category = Category(
        name=data['name'],
        slug=data['slug'],
        description=data.get('description'),
        image=data.get('image'),
        parent_id=parent_id,
        is_active=data.get('is_active', True),
    )

    db.session.add(category)
    db.session.commit()
    return category


def get_all_categories(user):
    query = Category.query
    if user.role != 'admin':
        query = query.filter_by(is_active=True)
    return query.order_by(Category.created_at.desc()).all()


def get_category_by_id(user, category_id):
    query = Category.query.filter_by(id=category_id)
    if user.role != 'admin':
        query = query.filter_by(is_active=True)
    return query.first()

 
def update_category(category_id, data):
    update_fields = {
        'name',
        'slug',
        'description',
        'image',
        'parent_id',
        'is_active',
    }
    unsupported_fields = set(data) - update_fields
    if unsupported_fields:
        fields = ', '.join(sorted(unsupported_fields))
        raise ValueError(f"Unsupported category fields: {fields}")

    category = Category.query.filter_by(id=category_id).first()
    if not category:
        return None

    if 'name' in data and Category.query.filter(
        Category.id != category_id,
        Category.name == data['name']
    ).first():
        raise CategoryConflictError("Category name already exists")

    if 'slug' in data and Category.query.filter(
        Category.id != category_id,
        Category.slug == data['slug']
    ).first():
        raise CategoryConflictError("Category slug already exists")

    parent_id = data.get('parent_id', category.parent_id)
    if parent_id is not None:
        parent = Category.query.filter_by(id=parent_id).first()
        if not parent:
            raise CategoryParentNotFoundError("Parent category not found")

        visited = set()
        while parent:
            if parent.id == category_id or parent.id in visited:
                raise ValueError("Category parent hierarchy cannot contain a cycle")
            visited.add(parent.id)
            parent = (
                Category.query.filter_by(id=parent.parent_id).first()
                if parent.parent_id is not None else None
            )

    for field in update_fields:
        if field in data:
            setattr(category, field, data[field])

    db.session.commit()
    return category


def archive_category(category_id):
    category = Category.query.filter_by(id=category_id).first()

    if not category:
        return None

    active_children = Category.query.filter_by(
        parent_id=category_id,
        is_active=True
    ).first()

    if active_children:
        raise ValueError(
            "Cannot archive category while active child categories exist"
        )

    category.is_active = False

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return category