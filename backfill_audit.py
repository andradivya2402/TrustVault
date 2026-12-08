
from app import create_app
from app.extensions import db
from app.models.audit import AuditLog, calculate_hash
from sqlalchemy import text

app = create_app()

with app.app_context():

    try:
        records = AuditLog.query.order_by(
            AuditLog.id.asc()
        ).all()

        previous_hash = "GENESIS"

        for record in records:

            current_hash = calculate_hash(
                record.actor_id,
                record.document_id,
                record.action,
                record.details,
                record.created_at,
                previous_hash
            )

            # Direct SQL update bypasses the ORM update listener.
            db.session.execute(
                text("""
                    UPDATE audit_logs
                    SET previous_hash = :previous_hash,
                        entry_hash = :entry_hash
                    WHERE id = :record_id
                """),
                {
                    "previous_hash": previous_hash,
                    "entry_hash": current_hash,
                    "record_id": record.id
                }
            )

            previous_hash = current_hash

        db.session.commit()

        print(f"Successfully backfilled {len(records)} audit records.")

    except Exception as error:
        db.session.rollback()
        print("BACKFILL ERROR:", error)
