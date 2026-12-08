
from app import create_app
from app.models.audit import AuditLog, calculate_hash

app = create_app()

with app.app_context():

    records = AuditLog.query.order_by(
        AuditLog.id.asc()
    ).all()

    previous_hash = "GENESIS"
    valid = True

    for record in records:

        expected_hash = calculate_hash(
            record.actor_id,
            record.document_id,
            record.action,
            record.details,
            record.created_at,
            previous_hash
        )

        if record.previous_hash != previous_hash:
            print("Previous hash mismatch:", record.id)
            valid = False

        if record.entry_hash != expected_hash:
            print("Entry hash mismatch:", record.id)
            valid = False

        previous_hash = record.entry_hash

    if valid:
        print(f"AUDIT CHAIN VALID - {len(records)} records verified.")
    else:
        print("AUDIT CHAIN INVALID")
