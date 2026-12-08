
import pandas as pd
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.schemas import (
    CarData,
    SellerAssistantData,
    CompareCarsRequest,
    CarRecommendationRequest,
    SimilarCarsRequest,
)

try:
    from app.services.car_price_service import predict_car_price
    PRICE_AVAILABLE = True
except Exception as e:
    print(f"WARNING: Price service unavailable: {e}")
    PRICE_AVAILABLE = False

try:
    from app.services.smart_seller_assistant import smart_seller_assistant
    SELLER_AVAILABLE = True
except Exception as e:
    print(f"WARNING: Seller service unavailable: {e}")
    SELLER_AVAILABLE = False

try:
    from app.services.car_comparison import compare_cars
    from app.services.car_recommendation import recommend_cars
    from app.services.similar_cars_service import find_similar_cars
except Exception as e:
    print(f"WARNING: ML services unavailable: {e}")

from app.database.db import get_db
from app.database.models import Car


# ==========================================
# Project Paths (kept for ML services)
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "artifacts" / "cars_recommendation.csv"


# ==========================================
# DataFrame — still used by ML services
# (comparison, recommendations, similar cars)
# ==========================================

numeric_columns = {
    "year": "float32", "mileage": "float32",
    "seller_rating": "float32", "driver_rating": "float32",
    "driver_reviews_num": "float32", "price_drop": "float32",
    "price": "float32", "mileage_missing": "float32",
    "mileage_needs_review": "float32", "accidents_or_damage": "float32",
    "one_owner": "float32", "personal_use_only": "float32",
    "car_age": "float32",
}

categorical_columns = [
    "manufacturer", "model", "engine", "transmission",
    "drivetrain", "fuel_type", "mpg", "exterior_color",
    "interior_color", "seller_name", "accident_status",
]

dtype_mapping = {
    **numeric_columns,
    **{col: "category" for col in categorical_columns},
}

try:
    cars_df = pd.read_csv(DATA_PATH, dtype=dtype_mapping, low_memory=True)
    print(f"DataFrame loaded: {len(cars_df):,} cars")
    print(f"Memory: {cars_df.memory_usage(deep=True).sum() / 1024**2:.1f} MB")
    ML_AVAILABLE = True
except Exception as e:
    print(f"WARNING: CSV not found — ML services disabled. ({e})")
    cars_df = None
    ML_AVAILABLE = False


# ==========================================
# FastAPI App
# ==========================================

app = FastAPI(title="CarHub AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Health / Info
# ==========================================

@app.get("/")
def home():
    return {"message": "CarHub AI", "cars": len(cars_df)}


# ==========================================
# Advanced Car Search (PostgreSQL)
# ==========================================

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

    # General keyword search
    if q.strip():
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Car.manufacturer.ilike(term),
                Car.model.ilike(term),
            )
        )

    # Exact manufacturer
    if manufacturer.strip():
        query = query.filter(Car.manufacturer.ilike(manufacturer.strip()))

    # Partial model
    if model.strip():
        query = query.filter(Car.model.ilike(f"%{model.strip()}%"))

    # Year range
    if min_year is not None:
        query = query.filter(Car.year >= min_year)
    if max_year is not None:
        query = query.filter(Car.year <= max_year)

    # Price range
    if min_price is not None:
        query = query.filter(Car.price >= min_price)
    if max_price is not None:
        query = query.filter(Car.price <= max_price)

    # Mileage
    if max_mileage is not None:
        query = query.filter(Car.mileage <= max_mileage)

    # Partial-match text filters
    text_filters = {
        "transmission":  (transmission,  Car.transmission),
        "fuel_type":     (fuel_type,     Car.fuel_type),
        "accident_status": (accident_status, Car.accident_status),
        "drivetrain":    (drivetrain,    Car.drivetrain),
        "engine":        (engine,        Car.engine),
        "exterior_color": (exterior_color, Car.exterior_color),
        "interior_color": (interior_color, Car.interior_color),
    }

    for _, (value, column) in text_filters.items():
        if value.strip():
            query = query.filter(column.ilike(f"%{value.strip()}%"))

    # Boolean filters
    YES = {"yes", "true", "1", "y"}
    NO  = {"no", "false", "0", "n"}

    for value, column in [
        (one_owner, Car.one_owner),
        (personal_use_only, Car.personal_use_only),
    ]:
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
            "id":                 row.id,
            "manufacturer":       row.manufacturer,
            "model":              row.model,
            "year":               row.year,
            "price":              row.price,
            "mileage":            row.mileage,
            "engine":             row.engine,
            "transmission":       row.transmission,
            "drivetrain":         row.drivetrain,
            "fuel_type":          row.fuel_type,
            "mpg":                row.mpg,
            "exterior_color":     row.exterior_color,
            "interior_color":     row.interior_color,
            "accident_status":    row.accident_status,
            "one_owner":          row.one_owner,
            "personal_use_only":  row.personal_use_only,
            "seller_name":        row.seller_name,
            "seller_rating":      row.seller_rating,
            "driver_rating":      row.driver_rating,
        })

    return {"total": total, "count": len(cars_out), "skip": skip, "limit": limit, "cars": cars_out}


# ==========================================
# Single Car by DB id
# ==========================================

@app.get("/cars/{car_id}")
def get_car(car_id: int, db: Session = Depends(get_db)):
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return {c.name: getattr(car, c.name) for c in Car.__table__.columns}


# ==========================================
# All Cars Paginated (DB)
# ==========================================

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


# ==========================================
# ML Endpoints (still use DataFrame)
# ==========================================

@app.post("/predict-price")
def predict_price_endpoint(car: CarData):
    if not PRICE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Price prediction service unavailable")
    try:
        prediction = predict_car_price(car.model_dump())
        return {"predicted_price": float(prediction[0])}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/smart-seller-assistant")
def smart_seller_endpoint(data: SellerAssistantData):
    if not SELLER_AVAILABLE:
        raise HTTPException(status_code=503, detail="Seller assistant service unavailable")
    try:
        return smart_seller_assistant(data.model_dump())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/compare-cars")
def compare_cars_endpoint(request: CompareCarsRequest):
    if not ML_AVAILABLE:
        raise HTTPException(status_code=503, detail="ML services unavailable on this deployment")
    try:
        return compare_cars(request.car_ids, request.weights)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/recommend-cars")
def recommend_cars_endpoint(request: CarRecommendationRequest):
    if not ML_AVAILABLE:
        raise HTTPException(status_code=503, detail="ML services unavailable on this deployment")
    try:
        results = recommend_cars(request.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    records = []
    for _, row in results.iterrows():
        record = {}
        for key, value in row.items():
            if pd.isna(value):
                value = None
            elif hasattr(value, "item"):
                value = value.item()
            record[key] = value
        records.append(record)

    return {"count": len(records), "results": records}


@app.post("/similar-cars")
def similar_cars_endpoint(request: SimilarCarsRequest):
    if not ML_AVAILABLE:
        raise HTTPException(status_code=503, detail="ML services unavailable on this deployment")
    try:
        results = find_similar_cars(car_index=request.car_index, top_n=request.top_n)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    records = []
    for _, row in results.iterrows():
        record = {}
        for key, value in row.items():
            if pd.isna(value):
                value = None
            elif hasattr(value, "item"):
                value = value.item()
            record[key] = value
        records.append(record)

    return {"count": len(records), "results": records}
