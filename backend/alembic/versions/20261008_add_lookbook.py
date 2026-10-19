"""add lookbook

Revision ID: 20261008_add_lookbook
Revises: 20261008_initial_business_models
Create Date: 2026-10-08 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261008_add_lookbook"
down_revision: Union[str, None] = "20261008_initial_business_models"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "looks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("image_url", sa.String(length=500), nullable=False),
        sa.Column("service_id", sa.Integer(), nullable=True),
        sa.Column("starting_price", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["service_id"], ["services.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_looks_id"), "looks", ["id"], unique=False)
    op.create_index(op.f("ix_looks_service_id"), "looks", ["service_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_looks_service_id"), table_name="looks")
    op.drop_index(op.f("ix_looks_id"), table_name="looks")
    op.drop_table("looks")
