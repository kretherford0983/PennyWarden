"""2.7.0 (#642): more repeat patterns for organization reminders (nth weekday, several weekdays, month end, end after N
times, weekdays only). Existing reminders are unchanged.

Revision ID: 0097_reminder_repeat_patterns
Revises: 0096_required_documentation
"""
import sqlalchemy as sa
from alembic import op

revision = "0097_reminder_repeat_patterns"
down_revision = "0096_required_documentation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("reminder") as b:
        b.alter_column("repeat_unit", existing_type=sa.String(8), type_=sa.String(16), existing_nullable=True)
        b.add_column(sa.Column("repeat_nth", sa.Integer(), nullable=True))
        b.add_column(sa.Column("repeat_weekdays", sa.Integer(), nullable=True))
        b.add_column(sa.Column("repeat_count", sa.Integer(), nullable=True))
        b.add_column(sa.Column("repeat_weekdays_only", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade() -> None:
    op.execute("UPDATE reminder SET repeat_unit = NULL, repeat_every = NULL "
               "WHERE repeat_unit IN ('NTH_WEEKDAY', 'WEEKDAYS', 'MONTH_END')")
    with op.batch_alter_table("reminder") as b:
        b.drop_column("repeat_weekdays_only")
        b.drop_column("repeat_count")
        b.drop_column("repeat_weekdays")
        b.drop_column("repeat_nth")
        b.alter_column("repeat_unit", existing_type=sa.String(16), type_=sa.String(8), existing_nullable=True)
