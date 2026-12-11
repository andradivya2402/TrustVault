
from datetime import datetime, timezone

from app.extensions import db


class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    storage_path = db.Column(
        db.String(500),
        unique=True,
        nullable=False
    )

    content_type = db.Column(
        db.String(100)
    )

    file_size = db.Column(
        db.BigInteger,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    owner = db.relationship(
        "User",
        backref="documents"
    )

    permissions = db.relationship(
        "DocumentPermission",
        backref="document",
        lazy=True,
        cascade="all,delete-orphan"
    )
