import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from redis import Redis
from rq import Queue

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL', 'postgresql://taskmanager:taskmanager@localhost:5432/taskmanager'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['REDIS_URL'] = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')

    db.init_app(app)
    migrate.init_app(app, db)

    redis_conn = Redis.from_url(app.config['REDIS_URL'])
    app.task_queue = Queue(connection=redis_conn)

    from app.routes.tasks import tasks_bp
    from app.routes.categories import categories_bp
    app.register_blueprint(tasks_bp)
    app.register_blueprint(categories_bp)

    return app
