"""Convert string columns to TEXT

Revision ID: 002
Revises: 001
Create Date: 2024-01-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None

TEXT_COLS = [
    "manufacturer", "model", "engine", "transmission",
    "drivetrain", "fuel_type", "mpg", "exterior_color",
    "interior_color", "accident_status", "seller_name",
]


def upgrade() -> None:
    for col in TEXT_COLS:
        op.alter_column(
            "cars", col,
            existing_type=sa.String(),
            type_=sa.Text(),
            existing_nullable=True,
        )


def downgrade() -> None:
    pass
