import pandas as pd
import numpy as np
from pathlib import Path

comparison_criteria = {'price': 'min', 'year': 'max', 'mileage': 'min', 'driver_rating': 'max', 'seller_rating': 'max'}
comparison_weights = {'price': 0.4, 'year': 0.2, 'mileage': 0.2, 'driver_rating': 0.1, 'seller_rating': 0.1}

def topsis(cars, weights, criteria):

    active_criteria = [
        col for col in criteria
        if cars[col].notna().all() and weights[col] > 0
    ]

    if not active_criteria:
        raise ValueError("No valid comparison criteria")

    matrix = cars[active_criteria].to_numpy(dtype=float)

    w = np.array([weights[col] for col in active_criteria])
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

    return results.sort_values("topsis_score", ascending=False)


def validate_weights(weights):

    if set(weights.keys()) != set(comparison_criteria.keys()):
        raise ValueError("Invalid comparison criteria")

    for value in weights.values():

        if not isinstance(value, (int, float)):
            raise ValueError("Weights must be numeric")

        if not np.isfinite(value) or value < 0:
            raise ValueError("Invalid weight")

    if sum(weights.values()) == 0:
        raise ValueError("Total weights must be greater than zero")

    return True


def compare_cars(car_ids, weights=None):

    if weights is None:
        weights = comparison_weights

    validate_weights(weights)

    if len(set(car_ids)) < 2:
        raise ValueError("Select at least two different cars")

    if not all(car_id in comparison_data.index for car_id in car_ids):
        raise ValueError("Invalid car ID")

    cars = comparison_data.loc[list(dict.fromkeys(car_ids))]

    results = topsis(
        cars,
        weights,
        comparison_criteria
    )

    return results




PROJECT_ROOT = Path(__file__).resolve().parents[3]

comparison_data = pd.read_csv(
    PROJECT_ROOT / "artifacts" / "cars_recommendation.csv"
)

comparison_data = comparison_data[
    (comparison_data["mileage_missing"] == False) &
    (comparison_data["mileage_needs_review"] == False)
].copy()
