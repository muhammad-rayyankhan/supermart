"""fix replenishment quantity constraint

Revision ID: a389731b79ce
Revises: 2c32fdb5d635
Create Date: 2026-11-06 00:18:51.389053
Last edited: Nov 6, 2026

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a389731b79ce'
down_revision: Union[str, Sequence[str], None] = '2c32fdb5d635'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Remove the incorrect quantity constraint.
    op.drop_constraint(
        "ck_replenishment_request_quantity_positive",
        "replenishment_requests",
        type_="check",
    )

    # Require replenishment quantities to be greater than zero.
    op.create_check_constraint(
        "ck_replenishment_request_quantity_positive",
        "replenishment_requests",
        "quantity > 0",
    )


def downgrade() -> None:
    # Remove the corrected quantity constraint.
    op.drop_constraint(
        "ck_replenishment_request_quantity_positive",
        "replenishment_requests",
        type_="check",
    )

    # Restore the previous constraint if this migration is reversed.
    op.create_check_constraint(
        "ck_replenishment_request_quantity_positive",
        "replenishment_requests",
        "quantity < 0",
    )
