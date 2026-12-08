
from datetime import datetime, timezone

from app.extensions import db


class DocumentPermission(db.Model):
    __tablename__ = "document_permissions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    document_id = db.Column(
        db.Integer,
        db.ForeignKey("documents.id"),
        nullable=False,
        index=True
    )

    shared_with_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    permission = db.Column(
        db.String(20),
        nullable=False
    )

    revoked = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    revoked_at = db.Column(
        db.DateTime(timezone=True)
    )
