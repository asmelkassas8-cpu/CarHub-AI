
import pandas as pd
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Dataset path
DATA_PATH = PROJECT_ROOT / "artifacts" / "cars_recommendation.csv"

cars = pd.read_csv(DATA_PATH)


def filter_cars(cars, preferences):

    results = cars.copy()

    budget = preferences["budget"]
    tolerance = preferences["tolerance"]

    results = results[
        results["price"].between(
            budget - tolerance,
            budget + tolerance
        )
    ]

    results = results[
        results["year"] >= preferences["min_year"]
    ]

    results = results[
        (results["mileage"] <= preferences["max_mileage"]) &
        (~results["mileage_missing"]) &
        (~results["mileage_needs_review"])
    ]

    manufacturer = preferences.get("manufacturer")

    if manufacturer:
        results = results[
            results["manufacturer"].str.lower()
            == manufacturer.lower()
        ]

    fuel_type = preferences.get("fuel_type")

    if fuel_type:
        results = results[
            results["fuel_type"].str.lower()
            == fuel_type.lower()
        ]

    if preferences.get("accident_free", True):
        results = results[
            results["accident_status"] == "No Reported Accident"
        ]

    return results


def calculate_scores(candidates, preferences, cars):

    results = candidates.copy()

    budget = preferences["budget"]
    tolerance = preferences["tolerance"]

    if tolerance > 0:
        results["price_score"] = (
            1 - abs(results["price"] - budget) / tolerance
        ).clip(0, 1) * 100
    else:
        results["price_score"] = (
            results["price"] == budget
        ).astype(float) * 100

    max_mileage = preferences["max_mileage"]

    results["mileage_score"] = (
        1 - results["mileage"] / max_mileage
    ).clip(0, 1) * 100

    min_year = preferences["min_year"]
    max_year = cars["year"].max()

    results["year_score"] = (
        (results["year"] - min_year) /
        max(max_year - min_year, 1)
    ).clip(0, 1) * 100

    results["accident_score"] = (
        results["accident_status"].map({
            "No Reported Accident": 100,
            "Unknown": 50,
            "Accident Reported": 0
        }).fillna(50)
    )

    results["recommendation_score"] = (
        results["price_score"] * 0.40 +
        results["mileage_score"] * 0.30 +
        results["year_score"] * 0.20 +
        results["accident_score"] * 0.10
    )

    return results


def recommend_cars(preferences):

    if preferences["budget"] <= 0:
        raise ValueError("Budget must be positive")

    if preferences["tolerance"] < 0:
        raise ValueError("Invalid tolerance")

    if preferences["min_year"] <= 0:
        raise ValueError("Invalid minimum year")

    if preferences["max_mileage"] <= 0:
        raise ValueError("Invalid mileage")

    if preferences["top_n"] <= 0:
        raise ValueError("Invalid top_n")

    candidates = filter_cars(cars, preferences)

    if candidates.empty:
        return candidates

    scored_cars = calculate_scores(
        candidates,
        preferences,
        cars
    )

    ranked_cars = scored_cars.sort_values(
        by="recommendation_score",
        ascending=False
    )

    diverse_cars = ranked_cars.drop_duplicates(
        subset=["manufacturer", "model"],
        keep="first"
    )

    return diverse_cars.head(
        preferences["top_n"]
    ).reset_index(drop=True)




