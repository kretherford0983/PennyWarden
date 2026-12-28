"""2.7.0 (#643): an organization reminder assigned to one role (null = Everyone).

Revision ID: 0095_reminder_assigned_role
Revises: 0094_user_reminder_soon_months
"""
import sqlalchemy as sa
from alembic import op

revision = "0095_reminder_assigned_role"
down_revision = "0094_user_reminder_soon_months"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("reminder") as b:
        b.add_column(sa.Column("assigned_role", sa.String(32), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("reminder") as b:
        b.drop_column("assigned_role")
