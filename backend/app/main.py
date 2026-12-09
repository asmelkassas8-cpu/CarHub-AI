import os
import statistics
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


def _safe(v, default=0.0):
    return v if v is not None else default


# ── Search ──────────────────────────────────────────────────────────────────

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


# ── Price Prediction ─────────────────────────────────────────────────────────

@app.post("/predict-price")
def predict_price_endpoint(car: CarData):
    query = supabase.table("cars").select("price")
    query = query.ilike("manufacturer", f"%{car.manufacturer}%")
    query = query.ilike("model", f"%{car.model}%")
    query = query.gte("year", car.year - 2)
    query = query.lte("year", car.year + 2)
    response = query.limit(200).execute()

    if not response.data:
        query = supabase.table("cars").select("price")
        query = query.ilike("manufacturer", f"%{car.manufacturer}%")
        query = query.gte("year", car.year - 3)
        query = query.lte("year", car.year + 3)
        response = query.limit(200).execute()

    prices = [d["price"] for d in response.data if d.get("price")]
    if not prices:
        raise HTTPException(status_code=404, detail="Not enough data to estimate price")

    prices.sort()
    n = len(prices)
    median = statistics.median(prices)

    # Mileage adjustment: -0.5% per 10k miles above 50k
    mileage_factor = max(0.75, 1 - max(0, car.mileage - 50000) / 10000 * 0.005)
    # Accident adjustment
    accident_factor = 0.85 if car.accidents_or_damage > 0 else 1.0
    adjusted = round(median * mileage_factor * accident_factor, 2)

    return {"predicted_price": adjusted, "sample_size": n, "method": "market_median"}


# ── Smart Seller Assistant ───────────────────────────────────────────────────

@app.post("/smart-seller-assistant")
def smart_seller_endpoint(data: SellerAssistantData):
    query = supabase.table("cars").select("price")
    query = query.ilike("manufacturer", f"%{data.manufacturer}%")
    query = query.ilike("model", f"%{data.model}%")
    query = query.gte("year", data.year - 2)
    query = query.lte("year", data.year + 2)
    response = query.limit(500).execute()

    prices = sorted([d["price"] for d in response.data if d.get("price")])
    if len(prices) < 3:
        raise HTTPException(status_code=404, detail="Not enough market data for analysis")

    n = len(prices)
    median = statistics.median(prices)
    q1 = prices[n // 4]
    q3 = prices[(3 * n) // 4]
    iqr = q3 - q1

    asking = data.price
    cheaper = sum(1 for p in prices if p < asking)
    equal = sum(1 for p in prices if p == asking)
    expensive = sum(1 for p in prices if p > asking)
    cheaper_pct = round(cheaper / n * 100, 1)
    rank = cheaper + 1

    # IQR anomaly detection
    low_fence = q1 - 1.5 * iqr
    high_fence = q3 + 1.5 * iqr
    if asking < low_fence:
        anomaly = "Underpriced"
    elif asking > high_fence:
        anomaly = "Overpriced"
    else:
        anomaly = "Normal"

    # Listing completeness
    scored_fields = {
        "manufacturer": data.manufacturer,
        "model": data.model,
        "year": data.year,
        "mileage": data.mileage,
        "price": data.price,
        "engine_size": data.engine_size,
        "cylinders": data.cylinders,
        "gears": data.gears,
        "transmission_type": data.transmission_type,
        "fuel_type": data.fuel_type_clean,
        "drivetrain": data.drivetrain_clean,
        "accident_status": data.accident_status,
    }
    filled = sum(1 for v in scored_fields.values() if v is not None and v != "" and v != 0)
    completeness_score = round(filled / len(scored_fields), 2)
    missing_fields = [k for k, v in scored_fields.items() if v is None or v == "" or v == 0]

    # Price simulation
    simulation = []
    for change in [-0.10, -0.05, 0.0, 0.05, 0.10]:
        sim_price = round(asking * (1 + change))
        sim_cheaper = sum(1 for p in prices if p < sim_price)
        simulation.append({
            "price": sim_price,
            "cheaper_percentage": round(sim_cheaper / n * 100, 1),
            "rank": sim_cheaper + 1,
        })

    return {
        "seller_price": asking,
        "total_competitors": n,
        "competitive_price_range": {
            "lower_price": round(q1, 2),
            "median_price": round(median, 2),
            "upper_price": round(q3, 2),
        },
        "price_position": {
            "cheaper_cars": cheaper,
            "equal_cars": equal,
            "expensive_cars": expensive,
            "cheaper_percentage": cheaper_pct,
            "rank": rank,
        },
        "listing_completeness": {
            "score": completeness_score,
            "missing_fields": missing_fields,
        },
        "price_anomaly": anomaly,
        "price_simulation": simulation,
    }


# ── Compare Cars (TOPSIS-style) ──────────────────────────────────────────────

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

    weights = request.weights or {"price": 0.4, "year": 0.2, "mileage": 0.2, "driver_rating": 0.1, "seller_rating": 0.1}

    prices = [_safe(c.get("price"), 1) for c in cars]
    years = [_safe(c.get("year"), 2000) for c in cars]
    mileages = [_safe(c.get("mileage"), 0) for c in cars]
    dr = [_safe(c.get("driver_rating"), 0) for c in cars]
    sr = [_safe(c.get("seller_rating"), 0) for c in cars]

    def norm_range(vals, lower_better=True):
        mn, mx = min(vals), max(vals)
        if mx == mn:
            return [1.0] * len(vals)
        normalized = [(v - mn) / (mx - mn) for v in vals]
        return [1 - x for x in normalized] if lower_better else normalized

    p_scores = norm_range(prices, lower_better=True)
    y_scores = norm_range(years, lower_better=False)
    m_scores = norm_range(mileages, lower_better=True)
    d_scores = norm_range(dr, lower_better=False)
    s_scores = norm_range(sr, lower_better=False)

    wp = weights.get("price", 0.4)
    wy = weights.get("year", 0.2)
    wm = weights.get("mileage", 0.2)
    wd = weights.get("driver_rating", 0.1)
    ws = weights.get("seller_rating", 0.1)

    topsis_scores = [
        round(wp * p + wy * y + wm * m + wd * d + ws * s, 4)
        for p, y, m, d, s in zip(p_scores, y_scores, m_scores, d_scores, s_scores)
    ]

    ranked = sorted(range(len(cars)), key=lambda i: topsis_scores[i], reverse=True)
    ranks = [0] * len(cars)
    for rank_pos, car_idx in enumerate(ranked):
        ranks[car_idx] = rank_pos + 1

    result_cars = []
    for i, car in enumerate(cars):
        result_cars.append({**car, "rank": ranks[i], "topsis_score": topsis_scores[i]})

    return {
        "used_criteria": list(weights.keys()),
        "cars": result_cars,
    }


# ── Recommendations ──────────────────────────────────────────────────────────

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

    response = query.limit(request.top_n * 3).execute()
    cars = response.data

    scored = []
    for car in cars:
        price = _safe(car.get("price"), request.budget)
        mileage = _safe(car.get("mileage"), request.max_mileage)
        year = _safe(car.get("year"), request.min_year)
        accident = car.get("accident_status") or ""

        price_score = max(0.0, 1 - abs(price - request.budget) / max(request.tolerance, 1))
        mileage_score = max(0.0, 1 - mileage / max(request.max_mileage, 1))
        year_score = min(1.0, (year - 2000) / 25)
        accident_score = 1.0 if "no" in accident.lower() else 0.5

        rec_score = round(
            0.4 * price_score + 0.3 * mileage_score + 0.2 * year_score + 0.1 * accident_score, 4
        )
        scored.append({
            **car,
            "recommendation_score": rec_score,
            "price_score": round(price_score, 4),
            "mileage_score": round(mileage_score, 4),
            "year_score": round(year_score, 4),
            "accident_score": round(accident_score, 4),
        })

    scored.sort(key=lambda x: x["recommendation_score"], reverse=True)
    top = scored[: request.top_n]
    return {"count": len(top), "results": top}


# ── Similar Cars ─────────────────────────────────────────────────────────────

@app.post("/similar-cars")
def similar_cars_endpoint(request: SimilarCarsRequest):
    car_resp = supabase.table("cars").select("*").eq("id", request.listing_id).execute()
    if not car_resp.data:
        raise HTTPException(status_code=404, detail="Car not found")

    car = car_resp.data[0]
    price = _safe(car.get("price"), 20000)
    year = int(_safe(car.get("year"), 2015))
    manufacturer = car.get("manufacturer") or ""

    query = supabase.table("cars").select("manufacturer,model,year,price,mileage,fuel_type,transmission,accident_status")
    query = query.ilike("manufacturer", f"%{manufacturer}%")
    query = query.gte("price", price * 0.7)
    query = query.lte("price", price * 1.3)
    query = query.gte("year", year - 3)
    query = query.lte("year", year + 3)
    query = query.neq("id", request.listing_id)
    response = query.limit(request.top_n * 4).execute()

    results = []
    for c in response.data:
        p = _safe(c.get("price"), price)
        y = _safe(c.get("year"), year)
        norm_price = abs(p - price) / max(price, 1)
        norm_year = abs(y - year) / 5
        distance = round((norm_price + norm_year) / 2, 4)
        results.append({**c, "distance": distance})

    results.sort(key=lambda x: x["distance"])
    return {"count": len(results[: request.top_n]), "results": results[: request.top_n]}
