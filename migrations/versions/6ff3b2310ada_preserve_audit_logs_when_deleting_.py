
"""preserve audit logs when deleting documents

Revision ID: 6ff3b2310ada
Revises: 3afd4c8b22f5
Create Date: 2026-12-11 15:15:07.241199
"""

from alembic import op

revision = "6ff3b2310ada"
down_revision = "3afd4c8b22f5"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("audit_logs") as batch_op:
        batch_op.drop_constraint(
            "audit_logs_document_id_fkey",
            type_="foreignkey"
        )

        batch_op.create_foreign_key(
            "audit_logs_document_id_fkey",
            "documents",
            ["document_id"],
            ["id"],
            ondelete="SET NULL"
        )


def downgrade():
    with op.batch_alter_table("audit_logs") as batch_op:
        batch_op.drop_constraint(
            "audit_logs_document_id_fkey",
            type_="foreignkey"
        )

        batch_op.create_foreign_key(
            "audit_logs_document_id_fkey",
            "documents",
            ["document_id"],
            ["id"]
        )
