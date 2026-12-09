from flask import Blueprint, request, jsonify
from extensions import db
from models.Policy import Policy

policies_bp = Blueprint(
    "policies",
    __name__,
    url_prefix="/api/policies"
)


@policies_bp.get("")
def get_policies():
    policies = Policy.query.all()

    return jsonify([
        {
            "id": policy.id,

            "device_group_id": policy.device_group_id,
            "device_group_name": policy.device_group.name,

            "role_id": policy.role_id,
            "role_name": policy.role.name,

            "frequency": policy.frequency
        }
        for policy in policies
    ])


@policies_bp.get("/<int:policy_id>")
def get_policy(policy_id):
    policy = Policy.query.get_or_404(policy_id)

    return jsonify({
        "id": policy.id,

        "device_group_id": policy.device_group_id,
        "device_group_name": policy.device_group.name,

        "role_id": policy.role_id,
        "role_name": policy.role.name,

        "frequency": policy.frequency
    })


@policies_bp.post("")
def create_policy():
    data = request.get_json()

    policy = Policy(
        device_group_id=data["device_group_id"],
        role_id=data["role_id"],
        frequency=data.get("frequency")
    )

    db.session.add(policy)
    db.session.commit()

    return jsonify({
        "message": "Policy created",
        "id": policy.id
    }), 201


@policies_bp.put("/<int:policy_id>")
def update_policy(policy_id):
    policy = Policy.query.get_or_404(policy_id)

    data = request.get_json()

    policy.device_group_id = data.get(
        "device_group_id",
        policy.device_group_id
    )

    policy.role_id = data.get(
        "role_id",
        policy.role_id
    )

    policy.frequency = data.get(
        "frequency",
        policy.frequency
    )

    db.session.commit()

    return jsonify({
        "message": "Policy updated"
    })


@policies_bp.delete("/<int:policy_id>")
def delete_policy(policy_id):
    policy = Policy.query.get_or_404(policy_id)

    db.session.delete(policy)
    db.session.commit()

    return jsonify({
        "message": "Policy deleted"
    })

@policies_bp.get("/user/<int:user_id>")
def get_user_policies(user_id):
    from models.User import User

    user = User.query.get_or_404(user_id)

    policies = Policy.query.filter_by(
        role_id=user.role_id
    ).all()

    return jsonify([
        {
            "id": policy.id,
            "device_group_id": policy.device_group_id,
            "device_group_name": policy.device_group.name,
            "role_id": policy.role_id,
            "role_name": policy.role.name,
            "frequency": policy.frequency
        }
        for policy in policies
    ])