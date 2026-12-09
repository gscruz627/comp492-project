from extensions import db

class User(db.Model):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(200), nullable=False)

    role_id = db.Column(
        db.Integer,
        db.ForeignKey("roles.id"),
        nullable=False
    )

    type = db.Column(db.String(50))

    role = db.relationship("Role", back_populates="users")

    assignments = db.relationship(
        "Assignment",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    requests = db.relationship(
        "Request",
        back_populates="user",
        cascade="all, delete-orphan"
    )