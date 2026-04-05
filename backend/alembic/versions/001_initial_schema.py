"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-04-03
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, UUID

_NOW = sa.text("now()")

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
        ),
        sa.Column(
            "email", sa.String(), nullable=False
        ),
        sa.Column(
            "hashed_password", sa.String(), nullable=False
        ),
        sa.Column(
            "full_name", sa.String(), nullable=True
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default="true",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=_NOW,
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )
    op.create_index(
        "ix_users_email", "users", ["email"], unique=True
    )

    op.create_table(
        "reports",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
        ),
        sa.Column(
            "user_id",
            UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("topic", sa.String(), nullable=False),
        sa.Column(
            "depth",
            sa.String(),
            nullable=False,
            server_default="deep",
        ),
        sa.Column(
            "status",
            sa.String(),
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "result_markdown", sa.Text(), nullable=True
        ),
        sa.Column(
            "quality_score", sa.Float(), nullable=True
        ),
        sa.Column(
            "error_message", sa.Text(), nullable=True
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=_NOW,
            nullable=False,
        ),
        sa.Column(
            "completed_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )
    op.create_index(
        "ix_reports_user_id", "reports", ["user_id"]
    )
    op.create_index(
        "ix_reports_status", "reports", ["status"]
    )

    op.create_table(
        "agent_logs",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
        ),
        sa.Column(
            "report_id",
            UUID(as_uuid=True),
            sa.ForeignKey("reports.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "agent_name", sa.String(), nullable=False
        ),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("data", JSONB(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=_NOW,
            nullable=False,
        ),
    )
    op.create_index(
        "ix_agent_logs_report_id",
        "agent_logs",
        ["report_id"],
    )


def downgrade() -> None:
    op.drop_table("agent_logs")
    op.drop_table("reports")
    op.drop_table("users")
