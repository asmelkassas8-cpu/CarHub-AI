from pathlib import Path

import joblib
import pandas as pd


# ==========================================
# 1. Load Model and Data
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

MODEL_PATH = ARTIFACTS_DIR / "similar_cars_knn.pkl"
DATA_PATH = ARTIFACTS_DIR / "similar_cars_data.csv"

knn_model = joblib.load(MODEL_PATH)

knn_data = pd.read_csv(DATA_PATH)

if not knn_data["listing_id"].is_unique:
    raise RuntimeError("KNN listing_id values must be unique")

knn_data = knn_data.set_index("listing_id", drop=False)


# ==========================================
# 2. Find Similar Cars
# ==========================================

def find_similar_cars(listing_id: int, top_n: int = 5):

    if top_n < 1 or top_n > 50:
        raise ValueError("top_n must be between 1 and 50")

    try:
        car_position = knn_data.index.get_loc(listing_id)
    except KeyError:
        raise ValueError("Invalid listing_id")

    distances, indices = knn_model.kneighbors(
        knn_model._fit_X[car_position],
        n_neighbors=top_n + 1
    )

    mask = indices[0] != car_position

    neighbor_indices = indices[0][mask][:top_n]
    neighbor_distances = distances[0][mask][:top_n]

    results = knn_data.iloc[neighbor_indices].copy()
    results["distance"] = neighbor_distances

    return results[
        [
            "manufacturer",
            "model",
            "year",
            "price",
            "mileage",
            "distance"
        ]
    ]