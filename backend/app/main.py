from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database.db import get_db
from app.database.models import Car

app = FastAPI(title="CarHub AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "CarHub AI", "status": "ok"}


@app.get("/search-cars")
def search_cars(
    q: str = Query(default=""),
    manufacturer: str = Query(default=""),
    model: str = Query(default=""),
    min_year: int | None = Query(default=None, ge=1900),
    max_year: int | None = Query(default=None, ge=1900),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    max_mileage: int | None = Query(default=None, ge=0),
    transmission: str = Query(default=""),
    fuel_type: str = Query(default=""),
    accident_status: str = Query(default=""),
    drivetrain: str = Query(default=""),
    engine: str = Query(default=""),
    exterior_color: str = Query(default=""),
    interior_color: str = Query(default=""),
    one_owner: str = Query(default=""),
    personal_use_only: str = Query(default=""),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Car)

    if q.strip():
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(Car.manufacturer.ilike(term), Car.model.ilike(term))
        )

    if manufacturer.strip():
        query = query.filter(Car.manufacturer.ilike(manufacturer.strip()))

    if model.strip():
        query = query.filter(Car.model.ilike(f"%{model.strip()}%"))

    if min_year is not None:
        query = query.filter(Car.year >= min_year)
    if max_year is not None:
        query = query.filter(Car.year <= max_year)

    if min_price is not None:
        query = query.filter(Car.price >= min_price)
    if max_price is not None:
        query = query.filter(Car.price <= max_price)

    if max_mileage is not None:
        query = query.filter(Car.mileage <= max_mileage)

    text_filters = {
        "transmission": (transmission, Car.transmission),
        "fuel_type": (fuel_type, Car.fuel_type),
        "accident_status": (accident_status, Car.accident_status),
        "drivetrain": (drivetrain, Car.drivetrain),
        "engine": (engine, Car.engine),
        "exterior_color": (exterior_color, Car.exterior_color),
        "interior_color": (interior_color, Car.interior_color),
    }

    for _, (value, column) in text_filters.items():
        if value.strip():
            query = query.filter(column.ilike(f"%{value.strip()}%"))

    YES = {"yes", "true", "1", "y"}
    NO = {"no", "false", "0", "n"}

    for value, column in [(one_owner, Car.one_owner), (personal_use_only, Car.personal_use_only)]:
        v = value.strip().lower()
        if v in YES:
            query = query.filter(column == 1.0)
        elif v in NO:
            query = query.filter(column == 0.0)

    total = query.count()
    rows = query.offset(skip).limit(limit).all()

    cars_out = []
    for row in rows:
        cars_out.append({
            "id": row.id,
            "manufacturer": row.manufacturer,
            "model": row.model,
            "year": row.year,
            "price": row.price,
            "mileage": row.mileage,
            "engine": row.engine,
            "transmission": row.transmission,
            "drivetrain": row.drivetrain,
            "fuel_type": row.fuel_type,
            "mpg": row.mpg,
            "exterior_color": row.exterior_color,
            "interior_color": row.interior_color,
            "accident_status": row.accident_status,
            "one_owner": row.one_owner,
            "personal_use_only": row.personal_use_only,
            "seller_name": row.seller_name,
            "seller_rating": row.seller_rating,
            "driver_rating": row.driver_rating,
        })

    return {"total": total, "count": len(cars_out), "skip": skip, "limit": limit, "cars": cars_out}


@app.get("/cars/{car_id}")
def get_car(car_id: int, db: Session = Depends(get_db)):
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return {c.name: getattr(car, c.name) for c in Car.__table__.columns}


@app.get("/all-cars")
def get_all_cars(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.query(Car).count()
    rows = db.query(Car).offset(skip).limit(limit).all()
    records = [{c.name: getattr(row, c.name) for c in Car.__table__.columns} for row in rows]
    return {"total": total, "count": len(records), "cars": records}


@app.post("/predict-price")
def predict_price_endpoint():
    raise HTTPException(status_code=503, detail="ML service unavailable on free tier")


@app.post("/smart-seller-assistant")
def smart_seller_endpoint():
    raise HTTPException(status_code=503, detail="ML service unavailable on free tier")


@app.post("/compare-cars")
def compare_cars_endpoint():
    raise HTTPException(status_code=503, detail="ML service unavailable on free tier")


@app.post("/recommend-cars")
def recommend_cars_endpoint():
    raise HTTPException(status_code=503, detail="ML service unavailable on free tier")


@app.post("/similar-cars")
def similar_cars_endpoint():
    raise HTTPException(status_code=503, detail="ML service unavailable on free tier")
