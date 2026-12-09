from extensions import db

class Device(db.Model):
    __tablename__ = "devices"
    __table_args__ = {"extend_existing": True}
    id = db.Column(db.Integer, primary_key=True)

    model_id = db.Column(
        db.Integer,
        db.ForeignKey("device_models.id"),
        nullable=False
    )

    serial_number = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    source_id = db.Column(
        db.Integer,
        db.ForeignKey("import_sources.id"),
        nullable=True
    )

    external_id = db.Column(
        db.String(200),
        nullable=True
    )

    last_imported_at = db.Column(
        db.DateTime,
        nullable=True
    )

    specs = db.Column(db.Text)

    model = db.relationship(
        "DeviceModel",
        back_populates="devices"
    )

    source = db.relationship(
        "ImportSource",
        back_populates="devices"
    )

    assignments = db.relationship(
        "Assignment",
        back_populates="device",
        cascade="all, delete-orphan"
    )