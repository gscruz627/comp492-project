from flask import Blueprint, request, jsonify
from extensions import db
from models.DeviceGroup import DeviceGroup

device_groups_bp = Blueprint(
    "device_groups",
    __name__,
    url_prefix="/api/device-groups"
)


@device_groups_bp.get("")
def get_device_groups():
    device_groups = DeviceGroup.query.all()

    return jsonify([
        {
            "id": device_group.id,
            "name": device_group.name
        }
        for device_group in device_groups
    ])


@device_groups_bp.get("/<int:device_group_id>")
def get_device_group(device_group_id):
    device_group = DeviceGroup.query.get_or_404(device_group_id)

    return jsonify({
        "id": device_group.id,
        "name": device_group.name
    })


@device_groups_bp.post("")
def create_device_group():
    data = request.get_json()

    device_group = DeviceGroup(
        name=data["name"]
    )

    db.session.add(device_group)
    db.session.commit()

    return jsonify({
        "message": "Device group created",
        "id": device_group.id
    }), 201


@device_groups_bp.put("/<int:device_group_id>")
def update_device_group(device_group_id):
    device_group = DeviceGroup.query.get_or_404(device_group_id)
    data = request.get_json()

    device_group.name = data.get(
        "name",
        device_group.name
    )

    db.session.commit()

    return jsonify({
        "message": "Device group updated"
    })


@device_groups_bp.delete("/<int:device_group_id>")
def delete_device_group(device_group_id):
    device_group = DeviceGroup.query.get_or_404(device_group_id)

    if device_group.device_models:
        return jsonify({
            "message": "Cannot delete this device group because it is being used by device models."
        }), 409

    if device_group.policies:
        return jsonify({
            "message": "Cannot delete this device group because it is being used by policies."
        }), 409

    db.session.delete(device_group)
    db.session.commit()

    return jsonify({
        "message": "Device group deleted"
    })