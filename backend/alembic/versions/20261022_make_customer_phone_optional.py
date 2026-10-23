"""make customer phone optional

Revision ID: 20261022_make_customer_phone_optional
Revises: 20261022_add_appointment_look
Create Date: 2026-10-22 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "20261022_make_customer_phone_optional"
down_revision: Union[str, None] = "20261022_add_appointment_look"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Customers may now give an email address instead of a phone number.
    # Batch mode rebuilds the table on SQLite and keeps all rows and indexes.
    with op.batch_alter_table("customers") as batch_op:
        batch_op.alter_column("phone", existing_type=sa.String(length=30), nullable=True)


def downgrade() -> None:
    # The old schema requires a phone, so email-only customers get an empty phone value.
    op.execute("UPDATE customers SET phone = '' WHERE phone IS NULL")
    with op.batch_alter_table("customers") as batch_op:
        batch_op.alter_column("phone", existing_type=sa.String(length=30), nullable=False)
