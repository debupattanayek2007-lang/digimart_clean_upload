import os
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable foreign key constraint enforcement on SQLite connections."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON;")
    cursor.close()


def init_db(app):
    """Initialize SQLAlchemy with the Flask app and create all tables."""
    db.init_app(app)
    with app.app_context():
        import models  # noqa: F401
        db.create_all()


def execute_schema_file(schema_path: str):
    """Execute raw SQL schema file directly if needed for fresh database setup."""
    if not os.path.exists(schema_path):
        raise FileNotFoundError(f"Schema file not found at {schema_path}")
    with open(schema_path, "r", encoding="utf-8") as f:
        sql_script = f.read()
    raw_conn = db.engine.raw_connection()
    try:
        cursor = raw_conn.cursor()
        cursor.executescript(sql_script)
        raw_conn.commit()
    finally:
        raw_conn.close()


def get_or_create(model, defaults=None, **kwargs):
    """Fetch an existing record or create a new one cleanly."""
    instance = model.query.filter_by(**kwargs).first()
    if instance:
        return instance, False
    params = dict(kwargs)
    if defaults:
        params.update(defaults)
    instance = model(**params)
    db.session.add(instance)
    return instance, True
