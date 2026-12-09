from extensions import db

class DeviceGroup(db.Model):
    __tablename__ = "device_groups"
    __table_args__ = {"extend_existing": True}
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    device_models = db.relationship(
        "DeviceModel",
        back_populates="device_group"
    )

    policies = db.relationship(
        "Policy",
        back_populates="device_group"
    )