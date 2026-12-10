from __future__ import annotations
from typing import Optional
from pydantic import BaseModel


class CarData(BaseModel):
    manufacturer: str
    model: str
    year: int
    mileage: int
    engine: str
    transmission: str
    drivetrain: str
    fuel_type: str
    accidents_or_damage: int
    one_owner: int
    personal_use_only: int
    driver_rating: float
    driver_reviews_num: int


class SellerAssistantData(BaseModel):
    manufacturer: str
    model: str
    year: int
    mileage: int
    price: float
    simulation_prices: Optional[list] = None

    engine_size: Optional[float] = None
    cylinders: Optional[float] = None
    gears: Optional[float] = None

    transmission_type: Optional[str] = None
    fuel_type_clean: Optional[str] = None
    drivetrain_clean: Optional[str] = None
    accident_status: Optional[str] = None

    turbo: int = 0
    is_supercharged: int = 0
    is_hybrid: int = 0
    is_electric: int = 0


class CompareCarsRequest(BaseModel):
    car_ids: list
    weights: Optional[dict] = None


class CarRecommendationRequest(BaseModel):
    budget: float
    tolerance: float = 3500
    min_year: int = 2015
    max_mileage: int = 100000
    manufacturer: Optional[str] = None
    fuel_type: Optional[str] = None
    accident_free: bool = True
    top_n: int = 5


class SimilarCarsRequest(BaseModel):
    listing_id: int
    top_n: int = 5
