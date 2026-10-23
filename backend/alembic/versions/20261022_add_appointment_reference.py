"""add appointment reference

Revision ID: 20261022_add_appointment_reference
Revises: 20261008_add_lookbook
Create Date: 2026-10-22 00:00:00.000000

"""
import random
import string
from datetime import date, datetime
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "20261022_add_appointment_reference"
down_revision: Union[str, None] = "20261008_add_lookbook"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _date_part(created_at) -> str:
    # SQLite returns DATETIME columns as strings; other backends return datetime objects.
    if isinstance(created_at, (datetime, date)):
        return created_at.strftime("%Y%m%d")
    return str(created_at)[:10].replace("-", "")


def upgrade() -> None:
    op.add_column("appointments", sa.Column("reference", sa.String(length=50), nullable=True))

    # Backfill existing rows using the same APPT-YYYYMMDD-XXXX format as backend.utils,
    # dated from the row's created_at so references stay meaningful.
    connection = op.get_bind()
    appointments = sa.table(
        "appointments",
        sa.column("id", sa.Integer),
        sa.column("reference", sa.String),
        sa.column("created_at", sa.DateTime),
    )
    rows = connection.execute(
        sa.select(appointments.c.id, appointments.c.created_at).where(appointments.c.reference.is_(None))
    ).all()

    used: set[str] = set()
    alphabet = string.ascii_uppercase + string.digits
    for row in rows:
        while True:
            reference = f"APPT-{_date_part(row.created_at)}-{''.join(random.choices(alphabet, k=4))}"
            if reference not in used:
                break
        used.add(reference)
        connection.execute(
            appointments.update().where(appointments.c.id == row.id).values(reference=reference)
        )

    op.create_index(op.f("ix_appointments_reference"), "appointments", ["reference"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_appointments_reference"), table_name="appointments")
    # SQLite needs batch mode to drop a column; it rebuilds the table and keeps all other data.
    with op.batch_alter_table("appointments") as batch_op:
        batch_op.drop_column("reference")
