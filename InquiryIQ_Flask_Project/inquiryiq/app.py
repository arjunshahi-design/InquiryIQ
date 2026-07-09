"""
InquiryIQ -- AI-Based Customer Inquiry Tracking & Admin Dashboard System
Application entry point (app factory pattern).
"""

from flask import Flask, render_template
from config import Config
import extensions


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # --- extensions ---
    extensions.db.init_app(app)
    extensions.login_manager.init_app(app)
    extensions.csrf.init_app(app)
    extensions.bcrypt.init_app(app)
    extensions.limiter.init_app(app)

    # --- security headers ---
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    # --- user loader ---
    from models import AdminUser

    @extensions.login_manager.user_loader
    def load_user(user_id):
        return AdminUser.query.get(int(user_id))

    # --- blueprints ---
    from blueprints.public.routes import public_bp
    from blueprints.auth.routes import auth_bp
    from blueprints.admin.routes import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp, url_prefix="/admin")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # --- error handlers ---
    @app.errorhandler(404)
    def not_found(e):
        return render_template(
            "public/error.html",
            code=404,
            message="That page doesn't exist."
        ), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template(
            "public/error.html",
            code=403,
            message="You don't have permission to view this."
        ), 403

    @app.errorhandler(413)
    def too_large(e):
        return render_template(
            "public/error.html",
            code=413,
            message="That file is too large to upload."
        ), 413

    # --- context processor ---
    @app.context_processor
    def inject_globals():
        from datetime import datetime
        from models import Enquiry
        from flask_login import current_user

        badge_count = 0

        if current_user.is_authenticated:
            badge_count = Enquiry.query.filter_by(status="new").count()

        return {
            "current_year": datetime.utcnow().year,
            "new_enquiry_badge": badge_count
        }

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)