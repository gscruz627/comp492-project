from flask import Blueprint, request, jsonify
from extensions import db
from models.DeviceModel import DeviceModel
from models.DeviceGroup import DeviceGroup

device_models_bp = Blueprint(
    "device_models",
    __name__,
    url_prefix="/api/device-models"
)


@device_models_bp.get("")
def get_device_models():
    device_models = DeviceModel.query.all()

    return jsonify([
        {
            "id": device_model.id,
            "brand": device_model.brand,
            "model": device_model.model,
            "image": device_model.image,
            "cpu": device_model.cpu,
            "ram": device_model.ram,
            "storage": device_model.storage,
            "device_group_id": device_model.device_group_id
        }
        for device_model in device_models
    ])


@device_models_bp.get("/<int:device_model_id>")
def get_device_model(device_model_id):
    device_model = DeviceModel.query.get_or_404(device_model_id)

    return jsonify({
        "id": device_model.id,
        "brand": device_model.brand,
        "model": device_model.model,
        "image": device_model.image,
        "cpu": device_model.cpu,
        "ram": device_model.ram,
        "storage": device_model.storage,
        "device_group_id": device_model.device_group_id
    })


@device_models_bp.post("")
def create_device_model():
    data = request.get_json()

    device_group = DeviceGroup.query.get(
        data["device_group_id"]
    )

    if not device_group:
        return jsonify({
            "message": "Device group does not exist."
        }), 400

    device_model = DeviceModel(
        brand=data["brand"],
        model=data["model"],
        image=data.get("image"),
        cpu=data.get("cpu"),
        ram=data.get("ram"),
        storage=data.get("storage"),
        device_group_id=data["device_group_id"]
    )

    db.session.add(device_model)
    db.session.commit()

    return jsonify({
        "message": "Device model created",
        "id": device_model.id
    }), 201


@device_models_bp.put("/<int:device_model_id>")
def update_device_model(device_model_id):
    device_model = DeviceModel.query.get_or_404(
        device_model_id
    )

    data = request.get_json()

    if "device_group_id" in data:
        device_group = DeviceGroup.query.get(
            data["device_group_id"]
        )

        if not device_group:
            return jsonify({
                "message": "Device group does not exist."
            }), 400

        device_model.device_group_id = data["device_group_id"]

    device_model.brand = data.get(
        "brand",
        device_model.brand
    )

    device_model.model = data.get(
        "model",
        device_model.model
    )

    device_model.image = data.get(
        "image",
        device_model.image
    )

    device_model.cpu = data.get(
        "cpu",
        device_model.cpu
    )

    device_model.ram = data.get(
        "ram",
        device_model.ram
    )

    device_model.storage = data.get(
        "storage",
        device_model.storage
    )

    db.session.commit()

    return jsonify({
        "message": "Device model updated"
    })


@device_models_bp.delete("/<int:device_model_id>")
def delete_device_model(device_model_id):
    device_model = DeviceModel.query.get_or_404(
        device_model_id
    )

    db.session.delete(device_model)
    db.session.commit()

    return jsonify({
        "message": "Device model deleted"
    })