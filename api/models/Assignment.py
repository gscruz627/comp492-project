from extensions import db
from datetime import datetime


class Assignment(db.Model):
    __tablename__ = "assignments"
    __table_args__ = {"extend_existing": True}

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    device_id = db.Column(
        db.Integer,
        db.ForeignKey("devices.id"),
        nullable=False
    )

    policy_id = db.Column(
        db.Integer,
        db.ForeignKey("policies.id", ondelete="RESTRICT"),
        nullable=True
    )

    assigned_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    user = db.relationship(
        "User",
        back_populates="assignments"
    )

    device = db.relationship(
        "Device",
        back_populates="assignments"
    )

    policy = db.relationship(
        "Policy",
        back_populates="assignments"
    )