from extensions import db


class ImportSource(db.Model):
    __tablename__ = "import_sources"
    __table_args__ = {"extend_existing": True}
    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    type = db.Column(
        db.String(50),
        nullable=False
    )

    enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    configuration = db.Column(
        db.Text,
        nullable=True
    )

    devices = db.relationship(
        "Device",
        back_populates="source"
    )
