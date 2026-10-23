"""add appointment look

Revision ID: 20261022_add_appointment_look
Revises: 20261022_add_appointment_reference
Create Date: 2026-10-22 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "20261022_add_appointment_look"
down_revision: Union[str, None] = "20261022_add_appointment_reference"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Batch mode lets SQLite add the foreign key; it rebuilds the table and keeps all existing rows.
    with op.batch_alter_table("appointments") as batch_op:
        batch_op.add_column(sa.Column("look_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key("fk_appointments_look_id_looks", "looks", ["look_id"], ["id"])
        batch_op.create_index(batch_op.f("ix_appointments_look_id"), ["look_id"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("appointments") as batch_op:
        batch_op.drop_index(batch_op.f("ix_appointments_look_id"))
        batch_op.drop_constraint("fk_appointments_look_id_looks", type_="foreignkey")
        batch_op.drop_column("look_id")
