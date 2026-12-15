"""
app.py - GramDoc Application Factory & Entry Point.
Coordinates Flask blueprints, secret session keys, and database initialization.
"""

import os
from flask import Flask
from database import init_db, get_db_path


def create_app(test_config=None) -> Flask:
    """Application factory pattern for GramDoc."""
    app = Flask(__name__, instance_relative_config=True)

    # Secret key for session encryption and flash messages
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "gramdoc-rural-health-secret-key-2026"),
        DATABASE=get_db_path(),
    )

    if test_config:
        app.config.update(test_config)

    # Initialize SQLite database schema
    with app.app_context():
        init_db(app.config["DATABASE"])

    # Register Blueprints
    from routes.auth_routes import auth_bp
    from routes.main_routes import main_bp
    from routes.patient_routes import patients_bp
    from routes.inventory_routes import inventory_bp
    from routes.visit_routes import visit_bp
    from routes.appointment_routes import appointments_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(visit_bp)
    app.register_blueprint(appointments_bp)

    # Context processor to make url_map check safe in templates
    @app.context_processor
    def inject_helpers():
        endpoints = [rule.endpoint for rule in app.url_map.iter_rules()]
        return {"url_map": endpoints}

    return app


if __name__ == "__main__":
    app = create_app()
    print("[*] GramDoc server running at: http://127.0.0.1:5000")
    print("[*] Press Ctrl+C in terminal to stop.")
    app.run(host="127.0.0.1", port=5000, debug=True)
