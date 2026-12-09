from flask import Blueprint, request, jsonify
from extensions import db
from models.Assignment import Assignment

assignments_bp = Blueprint(
    "assignments",
    __name__,
    url_prefix="/api/assignments"
)


@assignments_bp.get("")
def get_assignments():
    assignments = Assignment.query.all()

    return jsonify([
        {
            "id": assignment.id,
            "user_id": assignment.user_id,
            "device_id": assignment.device_id
        }
        for assignment in assignments
    ])


@assignments_bp.post("")
def create_assignment():

    from models.User import User
    from models.Device import Device
    from models.Policy import Policy

    data = request.get_json()

    user = User.query.get_or_404(
        data["user_id"]
    )

    existing_assignment = Assignment.query.filter_by(
        user_id=user.id
    ).first()

    if existing_assignment:
        return jsonify({
            "message": "This user already has a device assigned."
        }), 409


    device = Device.query.get_or_404(
        data["device_id"]
    )

    policy = Policy.query.get_or_404(
        data["policy_id"]
    )

    # Make sure the policy applies to the user
    if policy.role_id != user.role_id:
        return jsonify({
            "message": "This policy does not apply to this user."
        }), 400

    # Make sure the device belongs to the policy's device group
    if device.model.device_group_id != policy.device_group_id:
        return jsonify({
            "message": "This device does not belong to the policy's device group."
        }), 400

    # Make sure the device isn't already assigned
    if device.assignments:
        return jsonify({
            "message": "This device is already assigned."
        }), 409

    assignment = Assignment(
        user_id=user.id,
        device_id=device.id
    )

    db.session.add(assignment)
    db.session.commit()

    return jsonify({
        "message": "Device assigned",
        "id": assignment.id
    }), 201
@assignments_bp.delete("/<int:assignment_id>")
def remove_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)

    db.session.delete(assignment)
    db.session.commit()

    return jsonify({
        "message": "Assignment removed"
    })