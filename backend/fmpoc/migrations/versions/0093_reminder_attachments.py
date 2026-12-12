"""2.7.0 (#628): attachments on a resolved reminder (what was done) - attachment.reminder_id.

Revision ID: 0093_reminder_attachments
Revises: 0092_reminder_web_links
"""
import sqlalchemy as sa
from alembic import op

revision = "0093_reminder_attachments"
down_revision = "0092_reminder_web_links"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("attachment") as b:
        b.add_column(sa.Column("reminder_id", sa.Integer, nullable=True))
        b.create_index("ix_attachment_reminder_id", ["reminder_id"])


def downgrade() -> None:
    with op.batch_alter_table("attachment") as b:
        b.drop_index("ix_attachment_reminder_id")
        b.drop_column("reminder_id")
