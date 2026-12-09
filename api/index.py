from flask import Flask
from datetime import timedelta

from extensions import db, jwt
from models.Role import Role
from models.ImportSource import ImportSource


from controllers.users import users_bp
from controllers.assignments import assignments_bp
from controllers.device_groups import device_groups_bp
from controllers.device_models import device_models_bp
from controllers.devices import devices_bp
from controllers.policies import policies_bp
from controllers.requests import requests_bp
from controllers.roles import roles_bp

from models.Role import Role
from flask_cors import CORS


app = Flask(__name__)
CORS(
    app,
    resources={r"/api/*": {"origins": "*"}},
    allow_headers=["Content-Type", "Authorization"],
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
)

# JWT configuration
app.config["JWT_SECRET_KEY"] = "x3ThQKsvGYyR48Rd0p9YEbEcqtOap5zo"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=30)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize extensions
db.init_app(app)
jwt.init_app(app)


# Register controllers
app.register_blueprint(users_bp)
app.register_blueprint(devices_bp)
app.register_blueprint(device_models_bp)
app.register_blueprint(device_groups_bp)
app.register_blueprint(assignments_bp)
app.register_blueprint(requests_bp)
app.register_blueprint(policies_bp)
app.register_blueprint(roles_bp)

from flask import send_from_directory
import os

UI_FOLDER = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "ui")
)

@app.route("/ui/<path:filename>")
def serve_ui(filename):
    return send_from_directory(UI_FOLDER, filename)



with app.app_context():
    db.create_all()

    # Create default Admin role
    admin_role = Role.query.filter_by(name="Admin").first()

    if admin_role is None:
        admin_role = Role(name="Admin")
        db.session.add(admin_role)
        db.session.commit()


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)