import click
from flask import Flask, jsonify
from config import Config
from extensions import db, migrate, jwt, cors


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    import models  # noqa: F401  (registers tables for migrations)
    from routes import auth, profile, food, nutrition, diary, mealplan, dashboard
    for bp in (auth.bp, profile.bp, food.bp, nutrition.bp, diary.bp, mealplan.bp, dashboard.dash, dashboard.reports):
        app.register_blueprint(bp)

    # JWT errors -> consistent 401 JSON so the frontend can redirect to login
    @jwt.unauthorized_loader
    def _missing(reason):
        return jsonify({"error": "Login required"}), 401

    @jwt.invalid_token_loader
    def _invalid(reason):
        return jsonify({"error": "Invalid session, please log in again"}), 401

    @jwt.expired_token_loader
    def _expired(h, p):
        return jsonify({"error": "Session expired, please log in again"}), 401

    @app.errorhandler(413)
    def _too_big(e):
        return jsonify({"error": "File too large"}), 413

    @app.errorhandler(404)
    def _nf(e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def _err(e):
        return jsonify({"error": "Internal server error"}), 500

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.cli.command("seed-foods")
    def seed_cmd():
        """Load foods from data/foods.csv into PostgreSQL."""
        from services.seed import seed_foods
        click.echo(f"Seeded {seed_foods()} foods")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
