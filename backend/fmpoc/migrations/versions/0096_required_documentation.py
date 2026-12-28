"""2.7.0 (#673): Required documentation settings (on by default) and what a Fiscal Year was approved / closed under.

Revision ID: 0096_required_documentation
Revises: 0095_reminder_assigned_role
"""
import sqlalchemy as sa
from alembic import op

revision = "0096_required_documentation"
down_revision = "0095_reminder_assigned_role"
branch_labels = None
depends_on = None

FLAGS = ("require_approval_document", "require_audit_signoff", "require_cleared_to_close")


def upgrade() -> None:
    with op.batch_alter_table("workspace") as b:
        for name in FLAGS:
            b.add_column(sa.Column(name, sa.Boolean(), nullable=False, server_default=sa.true()))
    with op.batch_alter_table("fiscal_year") as b:
        b.add_column(sa.Column("approved_requirements", sa.JSON(), nullable=True))
        b.add_column(sa.Column("closed_requirements", sa.JSON(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("fiscal_year") as b:
        b.drop_column("closed_requirements")
        b.drop_column("approved_requirements")
    with op.batch_alter_table("workspace") as b:
        for name in FLAGS:
            b.drop_column(name)
