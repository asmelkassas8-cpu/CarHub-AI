
import pandas as pd
from pathlib import Path

from fastapi import FastAPI, HTTPException

from app.schemas import (
    CarData,
    SellerAssistantData,
    CompareCarsRequest,
    CarRecommendationRequest,
    SimilarCarsRequest,
)

from app.services.car_price_service import predict_car_price
from app.services.smart_seller_assistant import smart_seller_assistant
from app.services.car_comparison import compare_cars
from app.services.car_recommendation import recommend_cars
from app.services.similar_cars_service import find_similar_cars


# ==========================================
# Project Paths
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "artifacts" / "cars_recommendation.csv"

# Load recommendation dataset
cars = pd.read_csv(DATA_PATH)


# ==========================================
# FastAPI App
# ==========================================

app = FastAPI(title="CarHub AI")


@app.get("/")
def home():
    return {"message": "Welcome to CarHub AI"}


# ==========================================
# Basic Car Endpoints
# ==========================================

@app.post("/cars")
def create_car(car: CarData):
    return car.model_dump()


@app.get("/cars/{car_id}")
def get_car(car_id: int):

    if car_id < 0 or car_id >= len(cars):
        raise HTTPException(status_code=404, detail="Car not found")

    return cars.iloc[car_id].to_dict()


@app.get("/search")
def search_cars():
    return {"count": len(cars)}


# ==========================================
# Car Price Prediction
# ==========================================

@app.post("/predict-price")
def predict_price_endpoint(car: CarData):

    try:
        prediction = predict_car_price(car.model_dump())
        return {"predicted_price": float(prediction)}

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# ==========================================
# Smart Seller Assistant
# ==========================================

@app.post("/smart-seller-assistant")
def smart_seller_assistant_endpoint(data: SellerAssistantData):

    try:
        return smart_seller_assistant(data.model_dump())

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# ==========================================
# Car Comparison
# ==========================================

@app.post("/compare-cars")
def compare_cars_endpoint(request: CompareCarsRequest):

    try:
        return compare_cars(
            request.car_ids,
            request.weights
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# ==========================================
# Car Recommendation
# ==========================================

@app.post("/recommend-cars")
def recommend_cars_endpoint(request: CarRecommendationRequest):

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

    return {
        "count": len(records),
        "results": records
    }


# ==========================================
# Similar Cars Recommendation (KNN)
# ==========================================

@app.post("/similar-cars")
def similar_cars_endpoint(request: SimilarCarsRequest):

    try:
        results = find_similar_cars(
            car_index=request.car_index,
            top_n=request.top_n
        )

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

    return {
        "count": len(records),
        "results": records
    }
