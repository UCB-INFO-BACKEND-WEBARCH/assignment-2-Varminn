from flask import Blueprint, jsonify, request
from app import db
from app.models import Category
from app.schemas import CategorySchema

categories_bp = Blueprint('categories', __name__)

category_schema = CategorySchema()


@categories_bp.route('/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    result = []
    for cat in categories:
        result.append({
            "id": cat.id,
            "name": cat.name,
            "color": cat.color,
            "task_count": len(cat.tasks)
        })
    return jsonify({"categories": result}), 200


@categories_bp.route('/categories/<int:category_id>', methods=['GET'])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404
    return jsonify({
        "id": category.id,
        "name": category.name,
        "color": category.color,
        "tasks": [
            {"id": t.id, "title": t.title, "completed": t.completed}
            for t in category.tasks
        ]
    }), 200


@categories_bp.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json() or {}

    errors = category_schema.validate(data)
    if errors:
        return jsonify({"errors": errors}), 400

    existing = Category.query.filter_by(name=data['name']).first()
    if existing:
        return jsonify({"errors": {"name": ["Category with this name already exists."]}}), 400

    loaded = category_schema.load(data)
    category = Category(**loaded)
    db.session.add(category)
    db.session.commit()

    return jsonify(category_schema.dump(category)), 201


@categories_bp.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404
    if category.tasks:
        return jsonify({"error": "Cannot delete category with existing tasks. Move or delete tasks first."}), 400
    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Category deleted"}), 200
