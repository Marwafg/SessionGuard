import os
from flask import Flask
from .models import db


def create_app():
    app = Flask(__name__)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(os.path.join(root, "data"), exist_ok=True)
    db_path = os.path.join(root, "data", "sessionguard.db").replace("\\", "/")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + db_path
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    from .routes import bp
    from .dashboard import dash
    app.register_blueprint(bp)
    app.register_blueprint(dash)

    with app.app_context():
        db.create_all()
    return app
