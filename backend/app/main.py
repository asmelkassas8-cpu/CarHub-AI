import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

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
    min_year: int | None = Query(default=None),
    max_year: int | None = Query(default=None),
    min_price: float | None = Query(default=None),
    max_price: float | None = Query(default=None),
    max_mileage: int | None = Query(default=None),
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
):
    cols = "id,manufacturer,model,year,price,mileage,engine,transmission,drivetrain,fuel_type,mpg,exterior_color,interior_color,accident_status,one_owner,personal_use_only,seller_name,seller_rating,driver_rating"
    query = supabase.table("cars").select(cols, count="exact")

    if q.strip():
        query = query.or_(f"manufacturer.ilike.%{q.strip()}%,model.ilike.%{q.strip()}%")
    if manufacturer.strip():
        query = query.ilike("manufacturer", f"%{manufacturer.strip()}%")
    if model.strip():
        query = query.ilike("model", f"%{model.strip()}%")
    if min_year is not None:
        query = query.gte("year", min_year)
    if max_year is not None:
        query = query.lte("year", max_year)
    if min_price is not None:
        query = query.gte("price", min_price)
    if max_price is not None:
        query = query.lte("price", max_price)
    if max_mileage is not None:
        query = query.lte("mileage", max_mileage)
    if transmission.strip():
        query = query.ilike("transmission", f"%{transmission.strip()}%")
    if fuel_type.strip():
        query = query.ilike("fuel_type", f"%{fuel_type.strip()}%")
    if accident_status.strip():
        query = query.ilike("accident_status", f"%{accident_status.strip()}%")
    if drivetrain.strip():
        query = query.ilike("drivetrain", f"%{drivetrain.strip()}%")
    if engine.strip():
        query = query.ilike("engine", f"%{engine.strip()}%")
    if exterior_color.strip():
        query = query.ilike("exterior_color", f"%{exterior_color.strip()}%")
    if interior_color.strip():
        query = query.ilike("interior_color", f"%{interior_color.strip()}%")

    YES = {"yes", "true", "1", "y"}
    NO = {"no", "false", "0", "n"}
    if one_owner.strip().lower() in YES:
        query = query.eq("one_owner", 1.0)
    elif one_owner.strip().lower() in NO:
        query = query.eq("one_owner", 0.0)
    if personal_use_only.strip().lower() in YES:
        query = query.eq("personal_use_only", 1.0)
    elif personal_use_only.strip().lower() in NO:
        query = query.eq("personal_use_only", 0.0)

    response = query.range(skip, skip + limit - 1).execute()
    return {"total": response.count, "count": len(response.data), "skip": skip, "limit": limit, "cars": response.data}


@app.get("/cars/{car_id}")
def get_car(car_id: int):
    response = supabase.table("cars").select("*").eq("id", car_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Car not found")
    return response.data[0]


@app.get("/all-cars")
def get_all_cars(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    response = supabase.table("cars").select("*", count="exact").range(skip, skip + limit - 1).execute()
    return {"total": response.count, "count": len(response.data), "cars": response.data}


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
