from extensions import db

class Policy(db.Model):
    __tablename__ = "policies"
    __table_args__ = {"extend_existing": True}
    id = db.Column(db.Integer, primary_key=True)

    device_group_id = db.Column(
        db.Integer,
        db.ForeignKey("device_groups.id"),
        nullable=False
    )

    role_id = db.Column(
        db.Integer,
        db.ForeignKey("roles.id"),
        nullable=False
    )

    assignments = db.relationship(
        "Assignment",
        back_populates="policy"
    )

    frequency = db.Column(
        db.String(50)
    )

    device_group = db.relationship(
        "DeviceGroup",
        back_populates="policies"
    )

    role = db.relationship(
        "Role",
        back_populates="policies"
    )