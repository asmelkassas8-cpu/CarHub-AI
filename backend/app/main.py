import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client, Client

from app.schemas import (
    CarData,
    SellerAssistantData,
    CompareCarsRequest,
    CarRecommendationRequest,
    SimilarCarsRequest,
)

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "https://szcaftflpwergzgiruqp.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InN6Y2FmdGZscHdlcmd6Z2lydXFwIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTY3MjczNzksImV4cCI6MjExMjMwMzM3OX0.rgnmze86m16xOmgaEFDyEtMdtLJ9nE0RO0bGqJabU9Y")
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
def predict_price_endpoint(car: CarData):
    query = supabase.table("cars").select("price")
    query = query.ilike("manufacturer", f"%{car.manufacturer}%")
    query = query.ilike("model", f"%{car.model}%")
    query = query.gte("year", car.year - 2)
    query = query.lte("year", car.year + 2)
    response = query.limit(100).execute()

    if not response.data:
        query = supabase.table("cars").select("price")
        query = query.ilike("manufacturer", f"%{car.manufacturer}%")
        query = query.gte("year", car.year - 3)
        query = query.lte("year", car.year + 3)
        response = query.limit(100).execute()

    prices = [d["price"] for d in response.data if d.get("price")]
    if not prices:
        raise HTTPException(status_code=404, detail="Not enough data to estimate price")

    avg = sum(prices) / len(prices)
    return {"predicted_price": round(avg, 2), "sample_size": len(prices), "method": "market_average"}


@app.post("/smart-seller-assistant")
def smart_seller_endpoint(data: SellerAssistantData):
    query = supabase.table("cars").select("price")
    query = query.ilike("manufacturer", f"%{data.manufacturer}%")
    query = query.ilike("model", f"%{data.model}%")
    query = query.gte("year", data.year - 2)
    query = query.lte("year", data.year + 2)
    response = query.limit(100).execute()

    prices = [d["price"] for d in response.data if d.get("price")]
    if not prices:
        raise HTTPException(status_code=404, detail="Not enough market data")

    avg = sum(prices) / len(prices)
    mn = min(prices)
    mx = max(prices)
    diff = data.price - avg

    if diff > avg * 0.1:
        advice = "سعرك أعلى من السوق — فكر في تخفيض السعر لتبيع أسرع"
    elif diff < -avg * 0.1:
        advice = "سعرك أقل من السوق — يمكنك رفع السعر قليلاً"
    else:
        advice = "سعرك مناسب ومتوافق مع السوق"

    return {
        "advice": advice,
        "your_price": data.price,
        "market_avg": round(avg, 2),
        "market_min": round(mn, 2),
        "market_max": round(mx, 2),
        "sample_size": len(prices),
    }


@app.post("/compare-cars")
def compare_cars_endpoint(request: CompareCarsRequest):
    if len(request.car_ids) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 cars to compare")
    cars = []
    for car_id in request.car_ids:
        resp = supabase.table("cars").select("*").eq("id", car_id).execute()
        if resp.data:
            cars.append(resp.data[0])
    if len(cars) < 2:
        raise HTTPException(status_code=404, detail="One or more cars not found")
    return {"count": len(cars), "cars": cars}


@app.post("/recommend-cars")
def recommend_cars_endpoint(request: CarRecommendationRequest):
    query = supabase.table("cars").select("*", count="exact")
    query = query.gte("price", request.budget - request.tolerance)
    query = query.lte("price", request.budget + request.tolerance)
    query = query.gte("year", request.min_year)
    query = query.lte("mileage", request.max_mileage)
    if request.manufacturer:
        query = query.ilike("manufacturer", f"%{request.manufacturer}%")
    if request.fuel_type:
        query = query.ilike("fuel_type", f"%{request.fuel_type}%")
    if request.accident_free:
        query = query.ilike("accident_status", "%No accidents%")
    response = query.limit(request.top_n).execute()
    return {"count": len(response.data), "results": response.data}


@app.post("/similar-cars")
def similar_cars_endpoint(request: SimilarCarsRequest):
    car_resp = supabase.table("cars").select("*").eq("id", request.listing_id).execute()
    if not car_resp.data:
        raise HTTPException(status_code=404, detail="Car not found")

    car = car_resp.data[0]
    price = car.get("price") or 0
    year = car.get("year") or 2010
    manufacturer = car.get("manufacturer") or ""

    query = supabase.table("cars").select("*")
    query = query.ilike("manufacturer", f"%{manufacturer}%")
    query = query.gte("price", price * 0.7)
    query = query.lte("price", price * 1.3)
    query = query.gte("year", year - 3)
    query = query.lte("year", year + 3)
    query = query.neq("id", request.listing_id)
    response = query.limit(request.top_n).execute()
    return {"count": len(response.data), "results": response.data}
