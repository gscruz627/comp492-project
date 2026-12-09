from extensions import db

class DeviceModel(db.Model):
    __tablename__ = "device_models"
    __table_args__ = {"extend_existing": True}
    id = db.Column(db.Integer, primary_key=True)

    image = db.Column(db.String(1000), nullable=True)

    brand = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False)

    cpu = db.Column(db.String(100))
    ram = db.Column(db.String(50))
    storage = db.Column(db.String(50))

    device_group_id = db.Column(
        db.Integer,
        db.ForeignKey("device_groups.id"),
        nullable=False
    )

    device_group = db.relationship(
        "DeviceGroup",
        back_populates="device_models"
    )

    devices = db.relationship(
        "Device",
        back_populates="model"
    )

    requests = db.relationship(
        "Request",
        back_populates="device_model"
    )