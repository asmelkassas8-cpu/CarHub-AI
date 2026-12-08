from pathlib import Path
import pandas as pd
import numpy as np

comparison_criteria = {
    "price": "min",
    "year": "max",
    "mileage": "min",
    "driver_rating": "max",
    "seller_rating": "max",
}

comparison_weights = {
    "price": 0.4,
    "year": 0.2,
    "mileage": 0.2,
    "driver_rating": 0.1,
    "seller_rating": 0.1,
}


def validate_weights(weights):
    if set(weights.keys()) != set(comparison_criteria.keys()):
        raise ValueError("Invalid comparison criteria")

    for value in weights.values():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Weights must be numeric")

        if not np.isfinite(value) or value < 0:
            raise ValueError("Invalid weight")

    if sum(weights.values()) <= 0:
        raise ValueError("Total weights must be greater than zero")


def topsis(cars, weights, criteria):
    active_criteria = [
        col for col in criteria
        if cars[col].notna().all() and weights[col] > 0
    ]

    if not active_criteria:
        raise ValueError("No valid comparison criteria")

    matrix = cars[active_criteria].to_numpy(dtype=float)

    w = np.array([weights[col] for col in active_criteria], dtype=float)
    w = w / w.sum()

    norms = np.sqrt((matrix ** 2).sum(axis=0))
    norms[norms == 0] = 1

    normalized = matrix / norms
    weighted = normalized * w

    ideal_best = np.array([
        weighted[:, i].min() if criteria[col] == "min"
        else weighted[:, i].max()
        for i, col in enumerate(active_criteria)
    ])

    ideal_worst = np.array([
        weighted[:, i].max() if criteria[col] == "min"
        else weighted[:, i].min()
        for i, col in enumerate(active_criteria)
    ])

    distance_best = np.linalg.norm(weighted - ideal_best, axis=1)
    distance_worst = np.linalg.norm(weighted - ideal_worst, axis=1)

    total_distance = distance_best + distance_worst

    scores = np.divide(
        distance_worst,
        total_distance,
        out=np.full(len(cars), 0.5),
        where=total_distance != 0
    )

    results = cars.copy()
    results["topsis_score"] = scores

    results = results.sort_values(
        "topsis_score",
        ascending=False,
        kind="stable"
    )

    results["rank"] = np.arange(1, len(results) + 1)

    return results, active_criteria


def compare_cars(car_ids, weights=None):
    if weights is None:
        weights = comparison_weights

    validate_weights(weights)

    unique_ids = list(dict.fromkeys(car_ids))

    if len(unique_ids) < 2:
        raise ValueError("Select at least two different cars")

    invalid_ids = [
        car_id for car_id in unique_ids
        if car_id not in comparison_data.index
    ]

    if invalid_ids:
        raise ValueError(
            f"Cars with IDs {invalid_ids} are not eligible for comparison. "
            "Their mileage data is missing or needs review."
        )

    cars = comparison_data.loc[unique_ids]

    results, active_criteria = topsis(
        cars,
        weights,
        comparison_criteria
    )

    records = []

    for car_id, row in results.iterrows():
        record = row.astype(object).where(pd.notna(row), None).to_dict()
        record["id"] = int(car_id)
        record["rank"] = int(record["rank"])
        record["topsis_score"] = float(record["topsis_score"])
        records.append(record)

    return {
        "used_criteria": active_criteria,
        "cars": records,
    }


PROJECT_ROOT = Path(__file__).resolve().parents[3]

comparison_data = pd.read_csv(
    PROJECT_ROOT / "artifacts" / "cars_recommendation.csv"
)

comparison_data = comparison_data[
    (comparison_data["mileage_missing"] == False) &
    (comparison_data["mileage_needs_review"] == False)
].copy()
