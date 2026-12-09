from flask import Blueprint, request, jsonify
from extensions import db
from models.Device import Device
from models.Assignment import Assignment

devices_bp = Blueprint("devices", __name__, url_prefix="/api/devices")

@devices_bp.get("")
def get_devices():
    owner_id = request.args.get("owner_id", type=int)

    query = Device.query

    if owner_id:
        query = (
            query
            .join(Assignment)
            .filter(Assignment.user_id == owner_id)
        )

    devices = query.all()

    return jsonify([
        {
            "id": device.id,
            "model_id": device.model_id,
            "serial_number": device.serial_number,
            "specs": device.specs,
            "image": device.model.image,
            "model": f"{device.model.brand} {device.model.model}"
        }
        for device in devices
    ])


@devices_bp.get("/<int:device_id>")
def get_device(device_id):
    device = Device.query.get_or_404(device_id)

    return jsonify({
        "id": device.id,
        "model_id": device.model_id,
        "serial_number": device.serial_number,
        "specs": device.specs
    })


@devices_bp.post("")
def create_device():
    data = request.get_json()

    device = Device(
        model_id=data["model_id"],
        serial_number=data["serial_number"],
        specs=data.get("specs")
    )

    db.session.add(device)
    db.session.commit()

    return jsonify({
        "message": "Device created",
        "id": device.id
    }), 201


@devices_bp.put("/<int:device_id>")
def update_device(device_id):
    device = Device.query.get_or_404(device_id)
    data = request.get_json()

    device.model_id = data.get("model_id", device.model_id)
    device.serial_number = data.get("serial_number", device.serial_number)
    device.specs = data.get("specs", device.specs)

    db.session.commit()

    return jsonify({
        "message": "Device updated"
    })


@devices_bp.delete("/<int:device_id>")
def delete_device(device_id):
    device = Device.query.get_or_404(device_id)

    db.session.delete(device)
    db.session.commit()

    return jsonify({
        "message": "Device deleted"
    })


@devices_bp.get("/policy/<int:policy_id>")
def get_available_devices_for_policy(policy_id):
    from models.Policy import Policy
    from models.DeviceModel import DeviceModel

    policy = Policy.query.get_or_404(policy_id)

    devices = (
        Device.query
        .join(DeviceModel)
        .filter(
            DeviceModel.device_group_id == policy.device_group_id
        )
        .filter(
            ~Device.assignments.any()
        )
        .all()
    )

    return jsonify([
        {
            "id": device.id,
            "model_id": device.model_id,
            "model": (
                f"{device.model.brand} "
                f"{device.model.model}"
            ),
            "serial_number": device.serial_number,
            "specs": device.specs
        }
        for device in devices
    ])