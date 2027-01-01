"""2.7.1 (#729): Finalize for Reporting. A Fiscal Year can be final for its reports before it is closed; each time it is
finalized is kept with the figures of that moment. Existing years are unchanged (not finalized).

Revision ID: 0098_finalize_for_reporting
Revises: 0097_reminder_repeat_patterns
"""
import sqlalchemy as sa
from alembic import op

revision = "0098_finalize_for_reporting"
down_revision = "0097_reminder_repeat_patterns"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("fiscal_year") as b:
        b.add_column(sa.Column("finalized_at", sa.DateTime(), nullable=True))
        b.add_column(sa.Column("finalized_by_user_id", sa.Integer(), nullable=True))
    op.create_table(
        "fiscal_year_finalization",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("workspace_id", sa.Integer(), sa.ForeignKey("workspace.id"), nullable=False),
        sa.Column("fiscal_year_id", sa.Integer(), sa.ForeignKey("fiscal_year.id"), nullable=False),
        sa.Column("finalized_at", sa.DateTime(), nullable=False),
        sa.Column("finalized_by_user_id", sa.Integer(), nullable=True),
        sa.Column("figures", sa.JSON(), nullable=False),
        sa.Column("reopened_at", sa.DateTime(), nullable=True),
        sa.Column("reopened_by_user_id", sa.Integer(), nullable=True),
        sa.Column("reopen_reason", sa.String(500), nullable=True),
    )
    op.create_index("ix_fiscal_year_finalization_workspace_id", "fiscal_year_finalization", ["workspace_id"])
    op.create_index("ix_fiscal_year_finalization_fiscal_year_id", "fiscal_year_finalization", ["fiscal_year_id"])


def downgrade() -> None:
    op.drop_index("ix_fiscal_year_finalization_fiscal_year_id", "fiscal_year_finalization")
    op.drop_index("ix_fiscal_year_finalization_workspace_id", "fiscal_year_finalization")
    op.drop_table("fiscal_year_finalization")
    with op.batch_alter_table("fiscal_year") as b:
        b.drop_column("finalized_by_user_id")
        b.drop_column("finalized_at")
