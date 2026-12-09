from flask import Blueprint, request, jsonify
from extensions import db

from models.ImportSource import ImportSource
from models.Device import Device
from models.DeviceModel import DeviceModel
from models.DeviceGroup import DeviceGroup

import json
from datetime import datetime


import_sources_bp = Blueprint(
    "import_sources",
    __name__,
    url_prefix="/api/import-sources"
)


# =========================================================
# HELPERS
# =========================================================

def source_to_dict(source):

    configuration = {}

    if source.configuration:

        try:
            configuration = json.loads(source.configuration)

        except json.JSONDecodeError:
            configuration = {}

    # Do not return passwords/secrets to browser.
    safe_configuration = {}

    for key, value in configuration.items():

        if key.lower() in ["password", "client_secret", "secret"]:
            continue

        safe_configuration[key] = value

    return {
        "id": source.id,
        "name": source.name,
        "type": source.type,
        "enabled": source.enabled,
        "configuration": safe_configuration
    }


def load_configuration(source):

    if not source.configuration:
        return {}

    try:
        return json.loads(source.configuration)

    except json.JSONDecodeError:
        return {}


# =========================================================
# GET ALL SOURCES
# =========================================================

@import_sources_bp.get("")
def get_sources():

    sources = ImportSource.query.all()

    return jsonify([
        source_to_dict(source)
        for source in sources
    ])


# =========================================================
# GET ONE SOURCE
# =========================================================

@import_sources_bp.get("/<int:source_id>")
def get_source(source_id):

    source = ImportSource.query.get_or_404(source_id)

    return jsonify(source_to_dict(source))


# =========================================================
# CREATE SOURCE
# =========================================================

@import_sources_bp.post("")
def create_source():

    data = request.get_json() or {}

    name = data.get("name")
    source_type = data.get("type")
    configuration = data.get("configuration", {})

    if not name:
        return jsonify({"message": "Source name is required."}), 400

    if source_type not in ["ldap", "jamf", "intune"]:
        return jsonify({"message": "Invalid source type."}), 400

    source = ImportSource(
        name=name,
        type=source_type,
        enabled=data.get("enabled", True),
        configuration=json.dumps(configuration)
    )

    db.session.add(source)
    db.session.commit()

    return jsonify({
        "message": "Import source created.",
        "id": source.id
    }), 201


# =========================================================
# UPDATE SOURCE
# =========================================================

@import_sources_bp.put("/<int:source_id>")
def update_source(source_id):

    source = ImportSource.query.get_or_404(source_id)

    data = request.get_json() or {}

    if "name" in data:
        source.name = data["name"]

    if "enabled" in data:
        source.enabled = data["enabled"]

    if "type" in data:

        if data["type"] not in ["ldap", "jamf", "intune"]:
            return jsonify({"message": "Invalid source type."}), 400

        source.type = data["type"]

    if "configuration" in data:

        new_configuration = data["configuration"]
        old_configuration = load_configuration(source)

        for secret_key in ["password", "client_secret"]:

            if (
                secret_key in old_configuration
                and (
                    secret_key not in new_configuration
                    or not new_configuration[secret_key]
                )
            ):
                new_configuration[secret_key] = old_configuration[secret_key]

        source.configuration = json.dumps(new_configuration)

    db.session.commit()

    return jsonify({"message": "Import source updated."})


# =========================================================
# DELETE SOURCE
# =========================================================

@import_sources_bp.delete("/<int:source_id>")
def delete_source(source_id):

    source = ImportSource.query.get_or_404(source_id)

    devices = Device.query.filter_by(source_id=source.id).count()

    if devices > 0:
        return jsonify({
            "message": "Cannot delete this source because devices were imported from it."
        }), 409

    db.session.delete(source)
    db.session.commit()

    return jsonify({"message": "Import source deleted."})


# =========================================================
# TEST NEW SOURCE
# =========================================================

@import_sources_bp.post("/test")
def test_new_source():

    data = request.get_json() or {}

    source_type = data.get("type")

    configuration = data.get("configuration", {})

    try:

        if source_type == "ldap":

            from controllers.ldap_connector import test_connection
            test_connection(configuration)

        elif source_type == "jamf":

            from controllers.jamf_connector import test_connection
            test_connection(configuration)

        elif source_type == "intune":

            from controllers.intune_connector import test_connection
            test_connection(configuration)

        else:
            return jsonify({"message": "Invalid source type."}), 400

        return jsonify({"message": "Connection successful."})

    except Exception as e:
        return jsonify({"message": f"Connection failed: {str(e)}"}), 400


# =========================================================
# TEST EXISTING SOURCE
# =========================================================

@import_sources_bp.post("/<int:source_id>/test")
def test_source(source_id):

    source = ImportSource.query.get_or_404(source_id)

    configuration = load_configuration(source)

    try:

        if source.type == "ldap":

            from controllers.ldap_connector import test_connection
            test_connection(configuration)

        elif source.type == "jamf":

            from controllers.jamf_connector import test_connection
            test_connection(configuration)

        elif source.type == "intune":

            from controllers.intune_connector import test_connection
            test_connection(configuration)

        else:
            return jsonify({"message": "Unsupported source type."}), 400

        return jsonify({"message": "Connection successful."})

    except Exception as e:
        return jsonify({"message": f"Connection failed: {str(e)}"}), 400


# =========================================================
# IMPORT FROM SOURCE
# =========================================================

@import_sources_bp.post("/<int:source_id>/import")
def import_source(source_id):

    source = ImportSource.query.get_or_404(source_id)

    if not source.enabled:
        return jsonify({"message": "This import source is disabled."}), 400

    configuration = load_configuration(source)

    try:

        if source.type == "ldap":

            from controllers.ldap_connector import get_devices
            devices = get_devices(configuration)

        elif source.type == "jamf":

            from controllers.jamf_connector import get_devices
            devices = get_devices(configuration)

        elif source.type == "intune":

            from controllers.intune_connector import get_devices
            devices = get_devices(configuration)

        else:
            return jsonify({"message": "Unsupported source type."}), 400

        imported = 0
        updated = 0

        for external_device in devices:

            external_id = external_device.get("external_id")
            serial_number = external_device.get("serial_number")

            if not serial_number:
                continue

            # Find existing device by source + external ID first.
            device = None

            if external_id:
                device = Device.query.filter_by(
                    source_id=source.id,
                    external_id=external_id
                ).first()

            # If not found, try serial number.
            if not device:
                device = Device.query.filter_by(
                    serial_number=serial_number
                ).first()

            # Find or create DeviceModel.
            brand = external_device.get("brand", "Unknown")
            model_name = external_device.get("model", "Unknown")

            device_model = DeviceModel.query.filter_by(
                brand=brand,
                model=model_name
            ).first()

            if not device_model:

                # Imported devices need a device group.
                group = DeviceGroup.query.filter_by(name="Imported").first()

                if not group:
                    group = DeviceGroup(name="Imported")
                    db.session.add(group)
                    db.session.flush()

                device_model = DeviceModel(
                    brand=brand,
                    model=model_name,
                    image=external_device.get("image"),
                    cpu=external_device.get("cpu"),
                    ram=external_device.get("ram"),
                    storage=external_device.get("storage"),
                    device_group_id=group.id
                )

                db.session.add(device_model)
                db.session.flush()

            # Update existing device.
            if device:

                device.model_id = device_model.id
                device.serial_number = serial_number
                device.specs = external_device.get("specs")
                device.source_id = source.id
                device.external_id = external_id
                device.last_imported_at = datetime.utcnow()

                updated += 1

            # Create new device.
            else:

                device = Device(
                    model_id=device_model.id,
                    serial_number=serial_number,
                    specs=external_device.get("specs"),
                    source_id=source.id,
                    external_id=external_id,
                    last_imported_at=datetime.utcnow()
                )

                db.session.add(device)
                imported += 1

        db.session.commit()

        return jsonify({
            "message": f"Import completed. {imported} devices added and {updated} devices updated.",
            "imported": imported,
            "updated": updated
        })

    except Exception as e:

        db.session.rollback()

        return jsonify({"message": f"Import failed: {str(e)}"}), 500


# =========================================================
# CSV IMPORT
# =========================================================

@import_sources_bp.post("/csv/import")
def import_csv():

    if "file" not in request.files:
        return jsonify({"message": "CSV file is required."}), 400

    file = request.files["file"]

    if not file.filename.lower().endswith(".csv"):
        return jsonify({"message": "Only CSV files are supported."}), 400

    try:

        from controllers.csv_connectors import parse_csv

        devices = parse_csv(file)

        imported = 0
        updated = 0

        for external_device in devices:

            serial_number = external_device.get("serial_number")

            if not serial_number:
                continue

            device = Device.query.filter_by(
                serial_number=serial_number
            ).first()

            brand = external_device.get("brand", "Unknown")
            model_name = external_device.get("model", "Unknown")

            device_model = DeviceModel.query.filter_by(
                brand=brand,
                model=model_name
            ).first()

            if not device_model:

                group = DeviceGroup.query.filter_by(name="Imported").first()

                if not group:
                    group = DeviceGroup(name="Imported")
                    db.session.add(group)
                    db.session.flush()

                device_model = DeviceModel(
                    brand=brand,
                    model=model_name,
                    cpu=external_device.get("cpu"),
                    ram=external_device.get("ram"),
                    storage=external_device.get("storage"),
                    image=external_device.get("image"),
                    device_group_id=group.id
                )

                db.session.add(device_model)
                db.session.flush()

            if device:

                device.model_id = device_model.id
                device.specs = external_device.get("specs")
                device.last_imported_at = datetime.utcnow()

                updated += 1

            else:

                device = Device(
                    model_id=device_model.id,
                    serial_number=serial_number,
                    specs=external_device.get("specs"),
                    last_imported_at=datetime.utcnow()
                )

                db.session.add(device)
                imported += 1

        db.session.commit()

        return jsonify({
            "message": f"CSV import completed. {imported} devices added and {updated} devices updated.",
            "imported": imported,
            "updated": updated
        })

    except Exception as e:

        db.session.rollback()

        return jsonify({"message": f"CSV import failed: {str(e)}"}), 500
