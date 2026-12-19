"""add savings_report_leads table

Stores emails captured by the landing-page savings calculator together with
the calculator inputs the visitor chose.

Revision ID: a7b8c9d0e1f2
Revises: f5a6b7c8d9e0
Create Date: 2026-12-19 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a7b8c9d0e1f2"
down_revision: Union[str, None] = "f5a6b7c8d9e0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "savings_report_leads",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("attendees", sa.Integer(), nullable=False),
        sa.Column("moderators", sa.Integer(), nullable=False),
        sa.Column("hours_per_session", sa.Float(), nullable=False),
        sa.Column("parallel_sessions", sa.Integer(), nullable=False),
        sa.Column("sessions_per_month", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_savings_report_leads_email", "savings_report_leads", ["email"])
    op.create_index("ix_savings_report_leads_created_at", "savings_report_leads", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_savings_report_leads_created_at", table_name="savings_report_leads")
    op.drop_index("ix_savings_report_leads_email", table_name="savings_report_leads")
    op.drop_table("savings_report_leads")
