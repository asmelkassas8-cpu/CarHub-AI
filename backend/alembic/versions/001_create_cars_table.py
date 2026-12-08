"""Create cars table

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cars",
        sa.Column("id",                   sa.Integer(),     primary_key=True, autoincrement=True),
        sa.Column("manufacturer",         sa.String(100),   nullable=True),
        sa.Column("model",                sa.String(200),   nullable=True),
        sa.Column("year",                 sa.Integer(),     nullable=True),
        sa.Column("price",                sa.Float(),       nullable=True),
        sa.Column("mileage",              sa.Float(),       nullable=True),
        sa.Column("engine",               sa.String(200),   nullable=True),
        sa.Column("transmission",         sa.String(100),   nullable=True),
        sa.Column("drivetrain",           sa.String(100),   nullable=True),
        sa.Column("fuel_type",            sa.String(100),   nullable=True),
        sa.Column("mpg",                  sa.String(50),    nullable=True),
        sa.Column("exterior_color",       sa.String(100),   nullable=True),
        sa.Column("interior_color",       sa.String(100),   nullable=True),
        sa.Column("accident_status",      sa.String(100),   nullable=True),
        sa.Column("accidents_or_damage",  sa.Float(),       nullable=True),
        sa.Column("one_owner",            sa.Float(),       nullable=True),
        sa.Column("personal_use_only",    sa.Float(),       nullable=True),
        sa.Column("seller_name",          sa.String(200),   nullable=True),
        sa.Column("seller_rating",        sa.Float(),       nullable=True),
        sa.Column("driver_rating",        sa.Float(),       nullable=True),
        sa.Column("driver_reviews_num",   sa.Float(),       nullable=True),
        sa.Column("car_age",              sa.Float(),       nullable=True),
        sa.Column("price_drop",           sa.Float(),       nullable=True),
        sa.Column("mileage_missing",      sa.Float(),       nullable=True),
        sa.Column("mileage_needs_review", sa.Float(),       nullable=True),
    )

    op.create_index("idx_manufacturer",       "cars", ["manufacturer"])
    op.create_index("idx_model",              "cars", ["model"])
    op.create_index("idx_year",               "cars", ["year"])
    op.create_index("idx_price",              "cars", ["price"])
    op.create_index("idx_mileage",            "cars", ["mileage"])
    op.create_index("idx_fuel_type",          "cars", ["fuel_type"])
    op.create_index("idx_transmission",       "cars", ["transmission"])
    op.create_index("idx_manufacturer_model", "cars", ["manufacturer", "model"])
    op.create_index("idx_year_price",         "cars", ["year", "price"])


def downgrade() -> None:
    op.drop_table("cars")
