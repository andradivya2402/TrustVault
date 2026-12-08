
from datetime import datetime, timezone
import hashlib
import json

from flask import has_app_context
from sqlalchemy import event, text

from app.extensions import db


class AuditLog(db.Model):

    __tablename__ = "audit_logs"

    id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        primary_key=True
    )

    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    document_id = db.Column(
        db.Integer,
        db.ForeignKey("documents.id"),
        nullable=True
    )

    action = db.Column(
        db.String(50),
        nullable=False
    )

    details = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    previous_hash = db.Column(
        db.String(64),
        nullable=True
    )

    entry_hash = db.Column(
        db.String(64),
        nullable=True
    )


def calculate_hash(
    actor_id,
    document_id,
    action,
    details,
    created_at,
    previous_hash
):
    timestamp = created_at.isoformat()

    payload = {
        "actor_id": actor_id,
        "document_id": document_id,
        "action": action,
        "details": details,
        "created_at": timestamp,
        "previous_hash": previous_hash
    }

    canonical_data = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        canonical_data.encode("utf-8")
    ).hexdigest()


@event.listens_for(AuditLog, "before_insert")
def create_audit_hash(mapper, connection, target):

    # Serialize audit insertions in PostgreSQL transactions.
    if connection.dialect.name == "postgresql":
        connection.execute(text("SELECT pg_advisory_xact_lock(734821)"))

    previous = connection.execute(
        text("""
            SELECT entry_hash
            FROM audit_logs
            ORDER BY id DESC
            LIMIT 1
        """)
    ).scalar()

    target.previous_hash = previous or "GENESIS"

    if target.created_at is None:
        target.created_at = datetime.now(timezone.utc)

    target.entry_hash = calculate_hash(
        target.actor_id,
        target.document_id,
        target.action,
        target.details,
        target.created_at,
        target.previous_hash
    )


@event.listens_for(AuditLog, "before_update")
def prevent_audit_update(mapper, connection, target):

    raise ValueError("Audit records cannot be modified.")


@event.listens_for(AuditLog, "before_delete")
def prevent_audit_delete(mapper, connection, target):

    raise ValueError("Audit records cannot be deleted.")
