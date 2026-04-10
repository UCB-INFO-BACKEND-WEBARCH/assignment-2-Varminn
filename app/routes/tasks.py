from datetime import datetime, timedelta, timezone
from flask import Blueprint, jsonify, request, current_app
from app import db
from app.models import Task, Category
from app.schemas import TaskSchema, TaskUpdateSchema
from app.jobs import send_due_date_reminder

tasks_bp = Blueprint('tasks', __name__)

task_schema = TaskSchema()
task_update_schema = TaskUpdateSchema()


@tasks_bp.route('/tasks', methods=['GET'])
def get_tasks():
    completed_filter = request.args.get('completed')
    query = Task.query
    if completed_filter is not None:
        if completed_filter.lower() == 'true':
            query = query.filter_by(completed=True)
        elif completed_filter.lower() == 'false':
            query = query.filter_by(completed=False)
    tasks = query.all()
    return jsonify({"tasks": task_schema.dump(tasks, many=True)}), 200


@tasks_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(task_schema.dump(task)), 200


@tasks_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json() or {}

    errors = task_schema.validate(data)
    if errors:
        return jsonify({"errors": errors}), 400

    if data.get('category_id'):
        category = db.session.get(Category, data['category_id'])
        if not category:
            return jsonify({"errors": {"category_id": ["Category not found."]}}), 400

    loaded = task_schema.load(data)
    task = Task(**loaded)
    db.session.add(task)
    db.session.commit()

    notification_queued = False
    if task.due_date:
        now = datetime.now(timezone.utc)
        if task.due_date.tzinfo is None:
            due = task.due_date.replace(tzinfo=timezone.utc)
        else:
            due = task.due_date
        time_until_due = due - now
        if timedelta(0) < time_until_due <= timedelta(hours=24):
            current_app.task_queue.enqueue(send_due_date_reminder, task.id, task.title)
            notification_queued = True

    return jsonify({
        "task": task_schema.dump(task),
        "notification_queued": notification_queued
    }), 201


@tasks_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json() or {}

    errors = task_update_schema.validate(data)
    if errors:
        return jsonify({"errors": errors}), 400

    if 'category_id' in data and data['category_id'] is not None:
        category = db.session.get(Category, data['category_id'])
        if not category:
            return jsonify({"errors": {"category_id": ["Category not found."]}}), 400

    loaded = task_update_schema.load(data)
    for key, value in loaded.items():
        setattr(task, key, value)

    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify(task_schema.dump(task)), 200


@tasks_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"}), 200
