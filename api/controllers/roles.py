from flask import Blueprint, request, jsonify
from extensions import db
from models.Role import Role

roles_bp = Blueprint(
    "roles",
    __name__,
    url_prefix="/api/roles"
)


@roles_bp.get("")
def get_roles():
    roles = Role.query.all()

    return jsonify([
        {
            "id": role.id,
            "name": role.name
        }
        for role in roles
    ])


@roles_bp.get("/<int:role_id>")
def get_role(role_id):
    role = Role.query.get_or_404(role_id)

    return jsonify({
        "id": role.id,
        "name": role.name
    })


@roles_bp.post("")
def create_role():
    data = request.get_json()

    role = Role(
        name=data["name"]
    )

    db.session.add(role)
    db.session.commit()

    return jsonify({
        "message": "Role created",
        "id": role.id
    }), 201


@roles_bp.put("/<int:role_id>")
def update_role(role_id):
    role = Role.query.get_or_404(role_id)
    data = request.get_json()

    role.name = data.get(
        "name",
        role.name
    )

    db.session.commit()

    return jsonify({
        "message": "Role updated"
    })


@roles_bp.delete("/<int:role_id>")
def delete_role(role_id):
    role = Role.query.get_or_404(role_id)

    db.session.delete(role)
    db.session.commit()

    return jsonify({
        "message": "Role deleted"
    })