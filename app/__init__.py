from flask import Flask, render_template
from app.config import settings
from app.db import init_db
from app.routes.documents import bp as documents_bp
from app.routes.chat import bp as chat_bp
from app.routes.dashboard import bp as dashboard_bp


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DB_PATH"] = db_path or settings.DB_PATH

    init_db(app.config["DB_PATH"])

    app.register_blueprint(documents_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(dashboard_bp)

    @app.get("/")
    def index():
        return render_template("index.html", app_name=settings.APP_NAME)

    @app.get("/dashboard")
    def dashboard_page():
        return render_template("dashboard.html", app_name=settings.APP_NAME)

    @app.get("/health")
    def health():
        return {"status": "ok", "app": settings.APP_NAME}

    return app
