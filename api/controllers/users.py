from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from extensions import db
from models.User import User
from werkzeug.security import check_password_hash, generate_password_hash

users_bp = Blueprint("users", __name__, url_prefix="/api/users")

@users_bp.get("")
def get_users():
    users = User.query.all()

    return jsonify([
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "name": user.name,
            "role_id": user.role_id,
            "type": user.type
        }
        for user in users
    ])


@users_bp.get("/<int:user_id>")
def get_user(user_id):
    user = User.query.get_or_404(user_id)

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "name": user.name,
        "role_id": user.role_id,
        "type": user.type
    })

@users_bp.post("/login")
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "message": "Username and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({
            "message": "Invalid email or password"
        }), 401

    if not check_password_hash(user.password, password):
        return jsonify({
            "message": "Invalid email or password"
        }), 401

    token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "email": user.email,
            "role_id": user.role_id,
            "type": user.type
        }
    )

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "name": user.name,
            "role_id": user.role_id,
            "type": user.type
        }
    }), 200

@users_bp.get("/me")
@jwt_required()
def get_current_user():

    user_id = get_jwt_identity()

    user = User.query.get_or_404(user_id)

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "name": user.name,
        "role_id": user.role_id,
        "type": user.type
    })

@users_bp.post("/")
def register():

    data = request.get_json()

    # Only allow one user with role_id 1 (Admin)
    if data["role_id"] == 1:
        existing_admin = User.query.filter_by(role_id=1).first()

        if existing_admin:
            return jsonify({
                "message": "An Admin user already exists."
            }), 409

    user = User(
        username=data["username"],
        email=data["email"],
        name=data["name"],
        role_id=data["role_id"],
        type=data.get("type"),
        password=generate_password_hash(data["password"])
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "User created",
        "id": user.id
    }), 201

@users_bp.put("/<int:user_id>")
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    user.username = data.get("username", user.username)
    user.email = data.get("email", user.email)
    user.name = data.get("name", user.name)
    user.role_id = data.get("role_id", user.role_id)
    user.type = data.get("type", user.type)

    db.session.commit()

    return jsonify({
        "message": "User updated"
    })


@users_bp.delete("/<int:user_id>")
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "message": "User deleted"
    })