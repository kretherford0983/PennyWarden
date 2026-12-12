"""2.7.0 (#625): a reminder's Links list - web links (label + http/https URL), as JSON.

Revision ID: 0092_reminder_web_links
Revises: 0091_reminder_resolution_link
"""
import sqlalchemy as sa
from alembic import op

revision = "0092_reminder_web_links"
down_revision = "0091_reminder_resolution_link"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("reminder") as b:
        b.add_column(sa.Column("web_links", sa.JSON, nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("reminder") as b:
        b.drop_column("web_links")
