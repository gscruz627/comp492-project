from flask import Blueprint, request, jsonify
from extensions import db
from models.Request import Request
from models.User import User
from models.Policy import Policy
from models.Device import Device
from models.DeviceModel import DeviceModel

requests_bp = Blueprint(
    "requests",
    __name__,
    url_prefix="/api/requests"
)


def _get_request_data():
    data = request.get_json(force=True, silent=True) or {}

    if not isinstance(data, dict):
        raise ValueError("Invalid JSON payload.")

    return data


def _safe_int(value):
    try:
        if value is None:
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


@requests_bp.route("/", methods=["GET"])
def get_requests():
    requests = Request.query.order_by(Request.id.desc()).all()

    result = []
    for req in requests:
        result.append({
            "id": req.id,
            "user_id": req.user_id,
            "device_id": req.device_id,
            "policy_id": req.policy_id,
            "device_model_id": req.device_model_id,
            "request_type": req.request_type,
            "created_at": req.created_at.isoformat() if req.created_at else None,
            "updated_at": req.updated_at.isoformat() if req.updated_at else None,
        })

    return jsonify(result), 200


@requests_bp.route("/user/<int:user_id>", methods=["GET"])
def get_user_requests(user_id):
    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return jsonify({"message": "User not found."}), 404

    requests = Request.query.filter_by(user_id=user_id).order_by(Request.id.desc()).all()

    result = []
    for req in requests:
        result.append({
            "id": req.id,
            "user_id": req.user_id,
            "device_id": req.device_id,
            "policy_id": req.policy_id,
            "device_model_id": req.device_model_id,
            "request_type": req.request_type,
            "created_at": req.created_at.isoformat() if req.created_at else None,
            "updated_at": req.updated_at.isoformat() if req.updated_at else None,
        })

    return jsonify(result), 200


@requests_bp.route("/<int:request_id>", methods=["GET"])
def get_request(request_id):
    req = Request.query.filter_by(id=request_id).first()
    if req is None:
        return jsonify({"message": "Request not found."}), 404

    return jsonify({
        "id": req.id,
        "user_id": req.user_id,
        "device_id": req.device_id,
        "policy_id": req.policy_id,
        "device_model_id": req.device_model_id,
        "request_type": req.request_type,
        "created_at": req.created_at.isoformat() if req.created_at else None,
        "updated_at": req.updated_at.isoformat() if req.updated_at else None,
    }), 200


@requests_bp.route("/", methods=["POST"])
def create_request():
    try:
        data = _get_request_data()
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    required = ["user_id", "policy_id", "device_model_id", "request_type"]

    for field in required:
        if field not in data:
            return jsonify({"message": f"Missing required field: {field}"}), 400

    user_id = _safe_int(data["user_id"])
    policy_id = _safe_int(data["policy_id"])
    device_model_id = _safe_int(data["device_model_id"])
    request_type = data["request_type"]

    if user_id is None:
        return jsonify({"message": "user_id must be an integer."}), 400

    if policy_id is None:
        return jsonify({"message": "policy_id must be an integer."}), 400

    if device_model_id is None:
        return jsonify({"message": "device_model_id must be an integer."}), 400

    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return jsonify({"message": "User not found."}), 404

    policy = Policy.query.filter_by(id=policy_id).first()
    if policy is None:
        return jsonify({"message": "Policy not found."}), 404

    model = DeviceModel.query.filter_by(id=device_model_id).first()
    if model is None:
        return jsonify({"message": "Device model not found."}), 404

    device_id = data.get("device_id")
    if device_id is not None:
        device_id = _safe_int(device_id)
        if device_id is None:
            return jsonify({"message": "device_id must be an integer or null."}), 400

        device = Device.query.filter_by(id=device_id).first()
        if device is None:
            return jsonify({"message": "Device not found."}), 404

    new_request = Request(
        user_id=user_id,
        device_id=device_id,
        policy_id=policy_id,
        device_model_id=device_model_id,
        request_type=request_type,
    )

    db.session.add(new_request)
    db.session.commit()

    return jsonify({
        "message": "Request created successfully.",
        "request_id": new_request.id,
        "user_id": new_request.user_id,
        "device_id": new_request.device_id,
        "policy_id": new_request.policy_id,
        "device_model_id": new_request.device_model_id,
        "request_type": new_request.request_type,
    }), 201


@requests_bp.route("/<int:request_id>", methods=["PUT"])
def update_request(request_id):
    req = Request.query.filter_by(id=request_id).first()
    if req is None:
        return jsonify({"message": "Request not found."}), 404

    try:
        data = _get_request_data()
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    if "request_type" in data and data["request_type"] is not None:
        req.request_type = data["request_type"]

    if "device_id" in data:
        device_id = data["device_id"]
        if device_id is not None:
            device_id = _safe_int(device_id)
            if device_id is None:
                return jsonify({"message": "device_id must be an integer or null."}), 400

            device = Device.query.filter_by(id=device_id).first()
            if device is None:
                return jsonify({"message": "Device not found."}), 404

        req.device_id = device_id

    if "policy_id" in data and data["policy_id"] is not None:
        policy_id = _safe_int(data["policy_id"])
        if policy_id is None:
            return jsonify({"message": "policy_id must be an integer."}), 400

        policy = Policy.query.filter_by(id=policy_id).first()
        if policy is None:
            return jsonify({"message": "Policy not found."}), 404

        req.policy_id = policy_id

    if "device_model_id" in data and data["device_model_id"] is not None:
        device_model_id = _safe_int(data["device_model_id"])
        if device_model_id is None:
            return jsonify({"message": "device_model_id must be an integer."}), 400

        model = DeviceModel.query.filter_by(id=device_model_id).first()
        if model is None:
            return jsonify({"message": "Device model not found."}), 404

        req.device_model_id = device_model_id

    db.session.commit()

    return jsonify({
        "message": "Request updated successfully.",
        "request_id": req.id,
    }), 200


@requests_bp.route("/<int:request_id>", methods=["DELETE"])
def delete_request(request_id):
    req = Request.query.filter_by(id=request_id).first()
    if req is None:
        return jsonify({"message": "Request not found."}), 404

    db.session.delete(req)
    db.session.commit()

    return jsonify({"message": "Request deleted successfully."}), 200