
from flask import Flask
from config import Config
from api.extension import db
from api.routes.trainees import trainees_bp
from api.errors import register_error_handlers
from api import init_cors


def create_app(config_class=Config):
    app = Flask(__name__)

    # Load configuration
    if isinstance(config_class, str):
        app.config.from_object(config_class)
    else:
        app.config.from_object(config_class)

    # Initialize extensions
    init_cors(app)
    db.init_app(app)

    # Register routes
    app.register_blueprint(
        trainees_bp,
        url_prefix="/api/v1/trainees"
    )

    # Register error handlers
    register_error_handlers(app)

    return app


app = create_app()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

    app.run(debug=True)
