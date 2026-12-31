"""2.7.0 (#641): a user's near-term reminder window in months (0 = off; the Upcoming tab is hidden).

Revision ID: 0094_user_reminder_soon_months
Revises: 0093_reminder_attachments
"""
import sqlalchemy as sa
from alembic import op

revision = "0094_user_reminder_soon_months"
down_revision = "0093_reminder_attachments"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("app_user") as b:
        b.add_column(sa.Column("reminder_soon_months", sa.Integer, nullable=False, server_default="0"))


def downgrade() -> None:
    with op.batch_alter_table("app_user") as b:
        b.drop_column("reminder_soon_months")
