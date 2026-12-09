from extensions import db


class Request(db.Model):
    __tablename__ = "requests"
    __table_args__ = {"extend_existing": True}

    id = db.Column(db.Integer, primary_key=True)

    completed = db.Column(db.Boolean)
    comments = db.Column(db.Text)
    emergency = db.Column(db.Boolean, nullable=False, default=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    policy_id = db.Column(
        db.Integer,
        db.ForeignKey("policies.id", ondelete="RESTRICT"),
        nullable=True
    )

    device_model_id = db.Column(
        db.Integer,
        db.ForeignKey("device_models.id"),
        nullable=False
    )

    device_id = db.Column(
        db.Integer,
        db.ForeignKey("devices.id"),
        nullable=True
    )

    request_type = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(50), nullable=True)

    created_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship(
        "User",
        back_populates="requests"
    )

    device_model = db.relationship(
        "DeviceModel",
        back_populates="requests"
    )