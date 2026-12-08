from sqlalchemy import Column, Integer, Float, String, Text, Index
from .db import Base


class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Core info
    manufacturer = Column(Text, nullable=True)
    model        = Column(Text, nullable=True)
    year         = Column(Integer, nullable=True)
    price        = Column(Float,   nullable=True)
    mileage      = Column(Float,   nullable=True)

    # Specs
    engine       = Column(Text, nullable=True)
    transmission = Column(Text, nullable=True)
    drivetrain   = Column(Text, nullable=True)
    fuel_type    = Column(Text, nullable=True)
    mpg          = Column(Text, nullable=True)

    # Appearance
    exterior_color = Column(Text, nullable=True)
    interior_color = Column(Text, nullable=True)

    # History / ownership
    accident_status     = Column(Text,  nullable=True)
    accidents_or_damage = Column(Float, nullable=True)
    one_owner           = Column(Float, nullable=True)
    personal_use_only   = Column(Float, nullable=True)

    # Seller
    seller_name   = Column(Text,  nullable=True)
    seller_rating = Column(Float, nullable=True)

    # Driver
    driver_rating      = Column(Float, nullable=True)
    driver_reviews_num = Column(Float, nullable=True)

    # Computed
    car_age              = Column(Float, nullable=True)
    price_drop           = Column(Float, nullable=True)
    mileage_missing      = Column(Float, nullable=True)
    mileage_needs_review = Column(Float, nullable=True)

    __table_args__ = (
        Index("idx_manufacturer",        "manufacturer"),
        Index("idx_model",               "model"),
        Index("idx_year",                "year"),
        Index("idx_price",               "price"),
        Index("idx_mileage",             "mileage"),
        Index("idx_fuel_type",           "fuel_type"),
        Index("idx_transmission",        "transmission"),
        Index("idx_manufacturer_model",  "manufacturer", "model"),
        Index("idx_year_price",          "year", "price"),
    )
