"""CarHub AI — FastAPI backend with real ML models (no CSV loading at runtime)."""
from __future__ import annotations

import os
import re
import statistics
import threading
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

try:
    import xgboost as xgb
    import joblib
    from scipy.sparse import load_npz, csr_matrix, hstack
    from sklearn.neighbors import NearestNeighbors
    ML_AVAILABLE = True
except ImportError as _ml_err:
    ML_AVAILABLE = False
    _ml_import_error = str(_ml_err)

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

# ── Supabase ──────────────────────────────────────────────────────────────────

SUPABASE_URL = os.getenv("SUPABASE_URL", "https://szcaftflpwergzgiruqp.supabase.co")
SUPABASE_KEY = os.getenv(
    "SUPABASE_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InN6Y2FmdGZscHdlcmd6Z2lydXFwIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTY3MjczNzksImV4cCI6MjExMjMwMzM3OX0.rgnmze86m16xOmgaEFDyEtMdtLJ9nE0RO0bGqJabU9Y",
)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="CarHub AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── ML paths ──────────────────────────────────────────────────────────────────

ARTIFACTS_DIR = Path(__file__).resolve().parents[2] / "artifacts"

# ── Lazy ML loader ────────────────────────────────────────────────────────────
# No CSVs are loaded at runtime — Supabase is used for display data.
# The KNN _fit_X matrix stores feature vectors for all 750k cars.
# Supabase id = knn_position + 1  (data was imported row-by-row from listing 0).

_ml_lock = threading.Lock()
_ml = None


def _load_ml() -> dict:
    if not ML_AVAILABLE:
        raise RuntimeError(f"ML packages not installed: {_ml_import_error}")
    xgb_model = xgb.XGBRegressor()
    xgb_model.load_model(str(ARTIFACTS_DIR / "car_price_xgboost.json"))
    xgb_prep = joblib.load(ARTIFACTS_DIR / "car_preprocessing.pkl")
    knn_model = joblib.load(ARTIFACTS_DIR / "similar_cars_knn.pkl")
    seller_matrix = load_npz(str(ARTIFACTS_DIR / "seller_matrix.npz"))
    seller_prep = joblib.load(ARTIFACTS_DIR / "seller_preprocessing.pkl")
    return {
        "xgb_model": xgb_model,
        "xgb_prep": xgb_prep,
        "knn_model": knn_model,
        "seller_matrix": seller_matrix,
        "seller_prep": seller_prep,
    }


def _ensure_ml() -> dict:
    global _ml
    if _ml is not None:
        return _ml
    with _ml_lock:
        if _ml is None:
            _ml = _load_ml()
    return _ml


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe(v, default=0.0):
    return v if v is not None else default


# ── Price prediction (XGBoost) ────────────────────────────────────────────────

def _process_engine(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    eng = df["engine"].fillna("Unknown").astype(str)
    df["engine_size"] = pd.to_numeric(
        eng.str.extract(r"(\d+(?:\.\d+)?)\s*L\b", flags=re.IGNORECASE)[0], errors="coerce"
    )
    p1 = eng.str.extract(r"\b[IVWH][\s-]?(\d{1,2})\b", flags=re.IGNORECASE)[0]
    p2 = eng.str.extract(r"\b(\d{1,2})\s+Cylinders?\b", flags=re.IGNORECASE)[0]
    df["cylinders"] = pd.to_numeric(p1.fillna(p2), errors="coerce")
    df["turbo"] = eng.str.contains(r"\b(?:Turbo(?:charged)?|EcoBoost)\b", case=False, regex=True).astype(int)
    df["is_supercharged"] = eng.str.contains(r"\bSupercharged\b", case=False, regex=True).astype(int)
    df["is_hybrid"] = eng.str.contains(r"\bHybrid\b", case=False, regex=True).astype(int)
    df["is_electric"] = eng.str.contains(r"\bElectric\b", case=False, regex=True).astype(int)
    return df


def _process_transmission(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    t = df["transmission"].fillna("Unknown").astype(str).str.upper().str.strip()
    df["gears"] = pd.to_numeric(
        t.str.extract(r"\b(\d{1,2})\s*[- ]?\s*(?:SPEED|SPD)\b")[0], errors="coerce"
    )
    conds = [
        t.str.contains(r"\b(?:CVT|IVT|CONTINUOUSLY VARIABLE)\b"),
        t.str.contains(r"\b(?:DCT|DSG|DUAL[- ]CLUTCH)\b"),
        t.str.contains(r"\b(?:MANUAL|M/T)\b"),
        t.str.contains(r"\b(?:AUTOMATIC|AUTO|A/T|SHIFTRONIC|TIPTRONIC|SELECTSHIFT|SLCTSHFT)\b"),
    ]
    df["transmission_type"] = np.select(conds, ["CVT", "DCT", "Manual", "Automatic"], default="Unknown")
    return df


_FUEL_MAP = {
    "Gasoline": "Gasoline", "Gasoline Fuel": "Gasoline",
    "Regular Unleaded": "Gasoline", "Premium Unleaded": "Gasoline",
    "Premium": "Gasoline", "Premium (Required)": "Gasoline",
    "Gas": "Gasoline", "G": "Gasoline",
    "Diesel": "Diesel", "Diesel Fuel": "Diesel",
    "Bio Diesel": "Diesel", "Biodiesel": "Diesel",
    "Hybrid": "Hybrid", "Hybrid Fuel": "Hybrid",
    "Gasoline/Mild Electric Hybrid": "Hybrid", "Gas/Electric Hybrid": "Hybrid",
    "Plug-In Hybrid": "Plug-In Hybrid", "PHEV": "Plug-In Hybrid",
    "Plug-In Electric/Gas": "Plug-In Hybrid",
    "Electric": "Electric", "Electric Fuel System": "Electric",
    "E85 Flex Fuel": "Flex Fuel", "Flexible Fuel": "Flex Fuel",
    "Flex Fuel": "Flex Fuel", "Flex Fuel Capability": "Flex Fuel",
    "Compressed Natural Gas": "Natural Gas", "Natural Gas": "Natural Gas",
    "Unknown": "Unknown", "Unspecified": "Unknown",
}


def _process_fuel_type(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["fuel_type_clean"] = df["fuel_type"].map(_FUEL_MAP).fillna("Other")
    return df


def _process_drivetrain(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    d = df["drivetrain"].fillna("Unknown").astype(str).str.upper().str.strip()
    conds = [
        d.str.contains(r"FRONT[- ]WHEEL|FWD", regex=True),
        d.str.contains(r"REAR[- ]WHEEL|RWD", regex=True),
        d.str.contains(r"ALL[- ]WHEEL|AWD", regex=True),
        d.str.contains(r"FOUR[- ]WHEEL|4WD|4X4", regex=True),
    ]
    df["drivetrain_clean"] = np.select(conds, ["FWD", "RWD", "AWD", "4WD"], default="Unknown")
    return df


def _predict_price_xgb(raw: dict, xgb_model, prep) -> float:
    """Full XGBoost price prediction pipeline. Returns predicted price in USD."""
    df = pd.DataFrame([raw])
    df = _process_engine(df)
    df = _process_transmission(df)
    df = _process_fuel_type(df)
    df = _process_drivetrain(df)

    # Transmission corrections
    t = df["transmission"].fillna("").astype(str).str.upper()
    df.loc[t.str.contains(r"ECVT|ELECTRONICALLY CONTROLLED VARIABLE TRANSMISSION", regex=True), "transmission_type"] = "CVT"
    df.loc[t.str.contains(r"\bPDK\b|DOPPELKUPPLUNG", regex=True), "transmission_type"] = "DCT"

    # Engine missing indicators
    df["engine_info_missing"] = df["engine"].fillna("Unknown").astype(str).str.strip().str.lower().eq("unknown").astype(int)
    df["engine_size_missing"] = df["engine_size"].isna().astype(int)
    invalid = df["engine_size"] > 10
    df.loc[invalid, "engine_size_missing"] = 1
    df.loc[invalid, "engine_size"] = np.nan
    df["engine_size"] = df["engine_size"].fillna(prep["size_median"])

    # Cylinders
    eng_clean = df["engine"].fillna("").astype(str).str.replace(
        r"\b\d+\s*[- ]\s*valves?\b", "", regex=True, flags=re.IGNORECASE
    )
    cyl1 = eng_clean.str.extract(r"\b[VIHW]\s*(\d{1,2})\b", flags=re.IGNORECASE)[0]
    cyl2 = eng_clean.str.extract(r"\b(\d{1,2})[\s-]*Cyl(?:inders?)?\b", flags=re.IGNORECASE)[0]
    extracted = pd.to_numeric(cyl1.fillna(cyl2), errors="coerce")
    df["cylinders_missing"] = extracted.isna().astype(int)
    df["cylinders"] = extracted.fillna(prep["cylinders_median"])

    # Gears
    df["gears_missing"] = df["gears"].isna().astype(int)
    df["gears"] = df["gears"].fillna(prep["gears_median"])

    # Frequency encoding + scaling
    df["model_freq"] = df["model"].map(prep["model_freq"]).fillna(0)
    df[prep["scale_features"]] = prep["scaler"].transform(df[prep["scale_features"]])

    # Numerical matrix
    num = csr_matrix(df[prep["numerical_features"]].to_numpy(dtype=np.float32))

    # Categorical encoders
    encoded = [
        prep[name].transform(df[list(prep[name].feature_names_in_)])
        for name in ["manufacturer_encoder", "transmission_encoder",
                     "fuel_encoder", "drivetrain_encoder", "binary_encoder"]
    ]

    final = hstack([num, *encoded], format="csr")
    assert final.shape[1] == xgb_model.n_features_in_, \
        f"Feature count mismatch: expected {xgb_model.n_features_in_}, got {final.shape[1]}"
    return float(xgb_model.predict(final)[0])


# ── Similar Cars (KNN — Supabase for display, KNN for neighbors) ──────────────

def _find_similar_knn(listing_id: int, top_n: int, knn_model) -> list[dict]:
    """
    Uses the trained KNN model to find neighbors.
    listing_id is the Supabase row id (1-based).
    knn_position = listing_id - 1  (the data was imported in the same order).
    Car display data is then fetched from Supabase in a single query.
    """
    knn_pos = listing_id - 1
    if knn_pos < 0 or knn_pos >= knn_model.n_samples_fit_:
        return []

    ref_vec = knn_model._fit_X[knn_pos]
    distances, indices = knn_model.kneighbors(ref_vec, n_neighbors=top_n + 1)

    mask = indices[0] != knn_pos
    nb_indices = indices[0][mask][:top_n]
    nb_distances = distances[0][mask][:top_n]

    # Convert KNN positions → Supabase IDs (position + 1)
    supabase_ids = [int(idx) + 1 for idx in nb_indices]
    id_to_distance = {sid: round(float(nb_distances[i]), 6) for i, sid in enumerate(supabase_ids)}

    # Single Supabase query for all neighbor display data
    resp = supabase.table("cars").select(
        "id,manufacturer,model,year,price,mileage,fuel_type,transmission,accident_status"
    ).in_("id", supabase_ids).execute()

    results = [{**c, "distance": id_to_distance.get(c["id"], 999)} for c in resp.data]
    results.sort(key=lambda x: x["distance"])
    return results


# ── Seller assistant (KNN with pre-built seller_matrix) ───────────────────────

def _seller_prepare_car(seller_input: dict, sp: dict) -> csr_matrix:
    """Transform a seller's car dict into the seller feature space."""
    car = pd.DataFrame([seller_input])

    required_cols = sp["old_numerical_features"] + sp["categorical_features"] + sp["binary_features"]
    for col in required_cols:
        if col not in car.columns:
            car[col] = np.nan

    for col in ["engine_size", "cylinders", "gears"]:
        car[col] = pd.to_numeric(car[col], errors="coerce")
        car[col + "_missing"] = car[col].isna().astype(int)
        car[col] = car[col].fillna(sp["medians"].get(col, 0))

    for col in sp["old_numerical_features"]:
        car[col] = pd.to_numeric(car[col], errors="coerce")
        if col != "price":
            car[col] = car[col].fillna(sp["medians"].get(col, 0))

    scaled = sp["scaler"].transform(car[sp["old_numerical_features"]])
    scaled = np.delete(scaled, sp["price_index"], axis=1).astype(np.float32)

    for col in sp["categorical_features"]:
        car[col] = car[col].fillna("Unknown").astype(str)
    encoded = sp["encoder"].transform(car[sp["categorical_features"]])

    weighted_num = csr_matrix(scaled * np.array(sp["numerical_weights"], dtype=np.float32))
    weighted_cat = encoded.multiply(np.array(sp["categorical_weights"], dtype=np.float32))
    weighted_bin = csr_matrix(
        car[sp["binary_features"]].fillna(0).to_numpy(dtype=np.float32)
        * np.array(sp["binary_weights"], dtype=np.float32)
    )
    return hstack([weighted_num, weighted_cat, weighted_bin], format="csr")


def _seller_find_competitors(seller_input: dict, seller_matrix, sp: dict) -> list[dict]:
    """
    1. Query Supabase for same manufacturer/model/year ± 2 competitors.
    2. Use seller_matrix[id-1] to get their pre-built feature vectors.
    3. Run KNN to order by feature similarity to the seller's car.
    Returns a list of dicts with price and distance.
    """
    mfr = seller_input.get("manufacturer", "")
    mdl = seller_input.get("model", "")
    yr = int(seller_input.get("year", 2015))

    resp = (
        supabase.table("cars")
        .select("id,price,year,mileage")
        .ilike("manufacturer", f"%{mfr}%")
        .ilike("model", f"%{mdl}%")
        .gte("year", yr - 2)
        .lte("year", yr + 2)
        .limit(300)
        .execute()
    )
    if not resp.data or len(resp.data) < 3:
        return []

    # Keep only cars whose positions exist in seller_matrix
    n_matrix = seller_matrix.shape[0]
    valid = [c for c in resp.data if 0 <= c["id"] - 1 < n_matrix]
    if len(valid) < 3:
        return resp.data  # fall back to raw Supabase list

    comp_positions = [c["id"] - 1 for c in valid]
    comp_matrix = seller_matrix[comp_positions]

    car_vec = _seller_prepare_car(seller_input, sp)

    k = min(50, len(valid))
    knn = NearestNeighbors(n_neighbors=k, metric="euclidean", algorithm="brute")
    knn.fit(comp_matrix)
    distances, indices = knn.kneighbors(car_vec)

    results = []
    for rank_i, idx in enumerate(indices[0]):
        c = valid[idx]
        results.append({**c, "distance": round(float(distances[0][rank_i]), 6)})
    return results


def _seller_completeness(seller_input: dict, listing_weights: dict) -> dict:
    score = total_weight = 0.0
    missing = []
    for col, weight in listing_weights.items():
        if col == "gears" and seller_input.get("transmission_type") == "CVT":
            continue
        total_weight += weight
        v = seller_input.get(col)
        if v is None or str(v).strip().lower() in ("", "unknown", "none", "nan"):
            missing.append(col)
        else:
            score += weight
    pct = round(score / total_weight * 100, 2) if total_weight > 0 else 0
    return {"score": pct, "missing_fields": missing}


# ── FastAPI endpoints ─────────────────────────────────────────────────────────

@app.get("/")
def home():
    return {
        "message": "CarHub AI",
        "status": "ok",
        "ml": "xgboost+knn" if ML_AVAILABLE else "unavailable",
        "ml_error": _ml_import_error if not ML_AVAILABLE else None,
    }


@app.get("/debug")
def debug():
    import sys, platform
    pkgs = {}
    for name in ["xgboost", "sklearn", "scipy", "joblib", "pandas", "numpy"]:
        try:
            m = __import__(name)
            pkgs[name] = getattr(m, "__version__", "ok")
        except ImportError as e:
            pkgs[name] = f"MISSING: {e}"
    return {
        "python": sys.version,
        "platform": platform.platform(),
        "ml_available": ML_AVAILABLE,
        "packages": pkgs,
        "artifacts_dir": str(ARTIFACTS_DIR),
        "artifacts_exist": {f: (ARTIFACTS_DIR / f).exists() for f in [
            "car_price_xgboost.json", "car_preprocessing.pkl",
            "similar_cars_knn.pkl", "seller_matrix.npz", "seller_preprocessing.pkl"
        ]},
    }


# ── Search ────────────────────────────────────────────────────────────────────

@app.get("/search-cars")
def search_cars(
    q: str = Query(default=""),
    manufacturer: str = Query(default=""),
    model: str = Query(default=""),
    min_year: Optional[int] = Query(default=None),
    max_year: Optional[int] = Query(default=None),
    min_price: Optional[float] = Query(default=None),
    max_price: Optional[float] = Query(default=None),
    max_mileage: Optional[int] = Query(default=None),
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


# ── Price Prediction (XGBoost ML) ─────────────────────────────────────────────

@app.post("/predict-price")
def predict_price_endpoint(car: CarData):
    ml = _ensure_ml()
    try:
        predicted = _predict_price_xgb(car.model_dump(), ml["xgb_model"], ml["xgb_prep"])
        if not np.isfinite(predicted) or predicted <= 0:
            raise ValueError("Invalid model output")
        return {"predicted_price": round(predicted, 2), "currency": "USD", "method": "xgboost_ml"}
    except Exception as exc:
        # Fallback: market median
        try:
            q = (
                supabase.table("cars").select("price")
                .ilike("manufacturer", f"%{car.manufacturer}%")
                .ilike("model", f"%{car.model}%")
                .gte("year", car.year - 2).lte("year", car.year + 2)
                .limit(200).execute()
            )
            prices = sorted(d["price"] for d in q.data if d.get("price"))
            if not prices:
                raise HTTPException(status_code=404, detail="Not enough market data to estimate price")
            median = statistics.median(prices)
            mfactor = max(0.75, 1 - max(0, car.mileage - 50000) / 10000 * 0.005)
            afactor = 0.85 if car.accidents_or_damage > 0 else 1.0
            return {"predicted_price": round(median * mfactor * afactor, 2), "currency": "USD", "method": "market_median_fallback"}
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}")


# ── Similar Cars (KNN ML) ─────────────────────────────────────────────────────

@app.post("/similar-cars")
def similar_cars_endpoint(request: SimilarCarsRequest):
    car_resp = supabase.table("cars").select("*").eq("id", request.listing_id).execute()
    if not car_resp.data:
        raise HTTPException(status_code=404, detail="Car not found")
    car = car_resp.data[0]

    ml = _ensure_ml()
    results = _find_similar_knn(request.listing_id, request.top_n, ml["knn_model"])

    if not results:
        # Fallback for cars outside KNN range (IDs > 750k)
        price = _safe(car.get("price"), 20000)
        year = int(_safe(car.get("year"), 2015))
        mfr = car.get("manufacturer") or ""
        q = (
            supabase.table("cars")
            .select("manufacturer,model,year,price,mileage,fuel_type,transmission,accident_status")
            .ilike("manufacturer", f"%{mfr}%")
            .gte("price", price * 0.7).lte("price", price * 1.3)
            .gte("year", year - 3).lte("year", year + 3)
            .neq("id", request.listing_id)
            .limit(request.top_n * 4).execute()
        )
        fb = []
        for c in q.data:
            p = _safe(c.get("price"), price)
            y = _safe(c.get("year"), year)
            dist = round((abs(p - price) / max(price, 1) + abs(y - year) / 5) / 2, 4)
            fb.append({**c, "distance": dist})
        fb.sort(key=lambda x: x["distance"])
        results = fb[: request.top_n]

    return {"count": len(results), "results": results}


# ── Smart Seller Assistant (Seller KNN ML) ────────────────────────────────────

@app.post("/smart-seller-assistant")
def smart_seller_endpoint(data: SellerAssistantData):
    ml = _ensure_ml()
    sp = ml["seller_prep"]

    seller_input = {
        "manufacturer": data.manufacturer,
        "model": data.model,
        "year": float(data.year),
        "mileage": float(data.mileage),
        "price": float(data.price),
        "engine_size": data.engine_size,
        "cylinders": data.cylinders,
        "gears": data.gears,
        "transmission_type": data.transmission_type,
        "fuel_type_clean": data.fuel_type_clean,
        "drivetrain_clean": data.drivetrain_clean,
        "accident_status": data.accident_status,
        "turbo": float(data.turbo),
        "is_supercharged": float(data.is_supercharged),
        "is_hybrid": float(data.is_hybrid),
        "is_electric": float(data.is_electric),
        "engine_size_missing": 0 if data.engine_size is not None else 1,
        "cylinders_missing": 0 if data.cylinders is not None else 1,
        "gears_missing": 0 if data.gears is not None else 1,
    }

    competitors = _seller_find_competitors(seller_input, ml["seller_matrix"], sp)
    completeness = _seller_completeness(seller_input, sp["listing_weights"])

    if len(competitors) < 3:
        raise HTTPException(status_code=404, detail="Not enough competitor listings found for this vehicle.")

    prices = [float(c["price"]) for c in competitors if c.get("price")]
    if not prices:
        raise HTTPException(status_code=404, detail="Competitors found but no valid prices available.")

    prices.sort()
    n = len(prices)
    asking = float(data.price)
    median = statistics.median(prices)
    q1 = prices[n // 4]
    q3 = prices[(3 * n) // 4]
    iqr = q3 - q1

    cheaper = sum(1 for p in prices if p < asking)
    equal = sum(1 for p in prices if p == asking)
    expensive = sum(1 for p in prices if p > asking)

    # IQR anomaly detection
    if iqr > 0 and n >= 10:
        low_fence = q1 - 1.5 * iqr
        high_fence = q3 + 1.5 * iqr
        anomaly = "Underpriced" if asking < low_fence else ("Overpriced" if asking > high_fence else "Normal")
    else:
        anomaly = "Normal"

    # Price simulation ±10 %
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
            "cheaper_percentage": round(cheaper / n * 100, 1),
            "rank": cheaper + 1,
        },
        "listing_completeness": completeness,
        "price_anomaly": anomaly,
        "price_simulation": simulation,
    }


# ── Compare Cars (TOPSIS) ─────────────────────────────────────────────────────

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

    prices   = [_safe(c.get("price"), 1) for c in cars]
    years    = [_safe(c.get("year"), 2000) for c in cars]
    mileages = [_safe(c.get("mileage"), 0) for c in cars]
    dr       = [_safe(c.get("driver_rating"), 0) for c in cars]
    sr       = [_safe(c.get("seller_rating"), 0) for c in cars]

    def norm_range(vals, lower_better=True):
        mn, mx = min(vals), max(vals)
        if mx == mn:
            return [1.0] * len(vals)
        normalized = [(v - mn) / (mx - mn) for v in vals]
        return [1 - x for x in normalized] if lower_better else normalized

    topsis = [
        round(
            weights.get("price", 0.4)         * norm_range(prices,   True)[i]
            + weights.get("year", 0.2)         * norm_range(years,    False)[i]
            + weights.get("mileage", 0.2)      * norm_range(mileages, True)[i]
            + weights.get("driver_rating", 0.1)* norm_range(dr,       False)[i]
            + weights.get("seller_rating", 0.1)* norm_range(sr,       False)[i],
            4,
        )
        for i in range(len(cars))
    ]

    ranked = sorted(range(len(cars)), key=lambda i: topsis[i], reverse=True)
    ranks = [0] * len(cars)
    for rank_pos, idx in enumerate(ranked):
        ranks[idx] = rank_pos + 1

    return {
        "used_criteria": list(weights.keys()),
        "cars": [{**c, "rank": ranks[i], "topsis_score": topsis[i]} for i, c in enumerate(cars)],
    }


# ── Recommendations (Supabase + multi-factor scoring) ────────────────────────

@app.post("/recommend-cars")
def recommend_cars_endpoint(request: CarRecommendationRequest):
    query = (
        supabase.table("cars").select("*")
        .gte("price", request.budget - request.tolerance)
        .lte("price", request.budget + request.tolerance)
        .gte("year", request.min_year)
        .lte("mileage", request.max_mileage)
    )
    if request.manufacturer:
        query = query.ilike("manufacturer", f"%{request.manufacturer}%")
    if request.fuel_type:
        query = query.ilike("fuel_type", f"%{request.fuel_type}%")
    if request.accident_free:
        query = query.ilike("accident_status", "%No Reported Accident%")

    response = query.limit(request.top_n * 5).execute()

    scored = []
    for car in (response.data or []):
        price    = _safe(car.get("price"), request.budget)
        mileage  = _safe(car.get("mileage"), request.max_mileage)
        year     = _safe(car.get("year"), request.min_year)
        accident = car.get("accident_status") or ""

        price_score    = max(0.0, 1 - abs(price - request.budget) / max(request.tolerance, 1))
        mileage_score  = max(0.0, 1 - mileage / max(request.max_mileage, 1))
        year_score     = min(1.0, (year - 2000) / 25)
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

    # Deduplicate by manufacturer + model for variety
    seen: set[tuple] = set()
    diverse = []
    for car in scored:
        key = (car.get("manufacturer", ""), car.get("model", ""))
        if key not in seen:
            seen.add(key)
            diverse.append(car)
        if len(diverse) >= request.top_n:
            break

    return {"count": len(diverse), "results": diverse}
