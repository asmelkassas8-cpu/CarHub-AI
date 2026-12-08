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
    simulation_prices: list[float] | None = None

    engine_size: float | None = None
    cylinders: float | None = None
    gears: float | None = None

    transmission_type: str | None = None
    fuel_type_clean: str | None = None
    drivetrain_clean: str | None = None
    accident_status: str | None = None

    turbo: int = 0
    is_supercharged: int = 0
    is_hybrid: int = 0
    is_electric: int = 0


class CompareCarsRequest(BaseModel):
    car_ids: list[int]
    weights: dict[str, float] | None = None


class CarRecommendationRequest(BaseModel):
    budget: float
    tolerance: float = 3500
    min_year: int = 2015
    max_mileage: int = 100000
    manufacturer: str | None = None
    fuel_type: str | None = None
    accident_free: bool = True
    top_n: int = 5


class SimilarCarsRequest(BaseModel):
    listing_id: int
    top_n: int = 5