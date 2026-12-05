
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from scipy.sparse import csr_matrix, hstack, load_npz
from sklearn.neighbors import NearestNeighbors


# ==========================================
# Load Seller Assistant Artifacts
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BASE_DIR = PROJECT_ROOT / "artifacts"

seller_data = pd.read_csv(
    BASE_DIR / "similar_cars_data.csv"
)

seller_matrix = load_npz(
    BASE_DIR / "seller_matrix.npz"
)

seller_artifacts = joblib.load(
    BASE_DIR / "seller_preprocessing.pkl"
)

seller_scaler = seller_artifacts["scaler"]
seller_encoder = seller_artifacts["encoder"]

seller_weights = seller_artifacts["weights"]

seller_numerical_features = seller_artifacts["numerical_features"]
seller_categorical_features = seller_artifacts["categorical_features"]
seller_binary_features = seller_artifacts["binary_features"]

old_numerical_features = seller_artifacts["old_numerical_features"]
price_index = seller_artifacts["price_index"]

seller_num_weights = seller_artifacts["numerical_weights"]
seller_cat_weights = seller_artifacts["categorical_weights"]
seller_binary_weights = seller_artifacts["binary_weights"]

listing_weights = seller_artifacts["listing_weights"]
seller_medians = seller_artifacts["medians"]


if len(seller_data) != seller_matrix.shape[0]:
    raise ValueError("Dataset and matrix size mismatch")


# ==========================================
# Validate Seller Input
# ==========================================

def validate_seller_input(seller_input):

    errors = []

    required_fields = [
        "manufacturer", "model", "year", "mileage", "price"
    ]

    for col in required_fields:
        value = seller_input.get(col)

        if pd.isna(value) or str(value).strip().lower() in ["", "unknown"]:
            errors.append(f"{col} is required")

    if errors:
        return errors

    if not 1886 <= seller_input["year"] <= pd.Timestamp.now().year + 1:
        errors.append("Invalid year")

    if seller_input["mileage"] < 0:
        errors.append("Invalid mileage")

    if seller_input["price"] <= 0:
        errors.append("Invalid price")

    return errors


# ==========================================
# Get Competitors
# ==========================================

def get_competitors(seller_input):

    manufacturer = seller_input["manufacturer"]
    model = seller_input["model"]

    competitors = seller_data[
        (seller_data["manufacturer"] == manufacturer) &
        (seller_data["model"] == model)
    ].copy()

    return competitors


# ==========================================
# Prepare Seller Car
# ==========================================

def prepare_seller_car(seller_input):

    car = pd.DataFrame([seller_input])

    for col in ["engine_size", "cylinders", "gears"]:

        car[col + "_missing"] = car[col].isna().astype(int)

        car[col] = pd.to_numeric(car[col]).fillna(
            seller_data[col].median()
        )

    scaled = seller_scaler.transform(
        car[old_numerical_features]
    )

    scaled = np.delete(
        scaled, price_index, axis=1
    ).astype(np.float32)

    encoded = seller_encoder.transform(
        car[seller_categorical_features]
    )

    weighted_num = csr_matrix(
        scaled * seller_num_weights
    )

    weighted_cat = encoded.multiply(
        np.array(seller_cat_weights, dtype=np.float32)
    )

    weighted_binary = csr_matrix(
        car[seller_binary_features].to_numpy(dtype=np.float32)
        * seller_binary_weights
    )

    return hstack(
        [
            weighted_num,
            weighted_cat,
            weighted_binary
        ],
        format="csr"
    )


# ==========================================
# Find Nearest Competitors
# ==========================================

def find_nearest_competitors(seller_input, top_n=30):

    competitors = get_competitors(seller_input)

    if competitors.empty:
        return competitors

    car_matrix = prepare_seller_car(seller_input)

    competitor_indices = seller_data.index.get_indexer(
        competitors.index
    )

    competitor_matrix = seller_matrix[competitor_indices]

    k = min(top_n, len(competitors))

    knn = NearestNeighbors(
        n_neighbors=k,
        metric="euclidean",
        algorithm="brute",
        n_jobs=-1
    )

    knn.fit(competitor_matrix)

    distances, indices = knn.kneighbors(car_matrix)

    results = competitors.iloc[indices[0]].copy()

    results["distance"] = distances[0]

    return results


# ==========================================
# Listing Completeness
# ==========================================

def listing_completeness(seller_input):

    score = 0
    total_weight = 0
    missing_fields = []

    for col, weight in listing_weights.items():

        if col == "gears" and seller_input.get("transmission_type") == "CVT":
            continue

        total_weight += weight

        value = seller_input.get(col)

        if pd.isna(value) or str(value).strip().lower() in ["", "unknown"]:
            missing_fields.append(col)
        else:
            score += weight

    return {
        "score": round(score / total_weight * 100, 2),
        "missing_fields": missing_fields
    }


# ==========================================
# Detect Price Anomaly
# ==========================================

def detect_price_anomaly(seller_price, competitors):

    prices = competitors["price"].dropna()

    if len(prices) < 10:
        return "Insufficient competitors"

    q1 = prices.quantile(0.25)
    q3 = prices.quantile(0.75)

    iqr = q3 - q1

    if iqr == 0:
        return "Insufficient price variation"

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    if seller_price < lower_bound:
        return "Unusually Low Price"

    elif seller_price > upper_bound:
        return "Unusually High Price"

    else:
        return "Not Flagged"


# ==========================================
# Simulate Price
# ==========================================

def simulate_price(new_price, competitors):

    if competitors.empty:
        return {"message": "No competitors found"}

    cheaper = int(
        (competitors["price"] < new_price).sum()
    )

    percentage = (cheaper / len(competitors)) * 100

    return {
        "price": float(new_price),
        "cheaper_percentage": round(percentage, 2),
        "rank": cheaper + 1
    }


# ==========================================
# Smart Seller Assistant
# ==========================================

def smart_seller_assistant(
    seller_input,
    top_n=30,
    simulation_prices=None
):

    errors = validate_seller_input(seller_input)

    if errors:
        return {"errors": errors}

    competitors = find_nearest_competitors(
        seller_input,
        top_n
    )

    completeness = listing_completeness(seller_input)

    if competitors.empty:
        return {
            "message": "No competitors found",
            "listing_completeness": completeness
        }

    prices = competitors["price"]

    seller_price = float(seller_input["price"])

    q1 = float(prices.quantile(0.25))
    median_price = float(prices.median())
    q3 = float(prices.quantile(0.75))

    cheaper = int((prices < seller_price).sum())
    equal = int((prices == seller_price).sum())
    expensive = int((prices > seller_price).sum())

    return {
        "seller_price": seller_price,
        "total_competitors": len(competitors),

        "competitive_price_range": {
            "lower_price": q1,
            "median_price": median_price,
            "upper_price": q3
        },

        "price_position": {
            "cheaper_cars": cheaper,
            "equal_cars": equal,
            "expensive_cars": expensive,

            "cheaper_percentage": round(
                cheaper / len(competitors) * 100, 2
            ),

            "rank": cheaper + 1
        },

        "listing_completeness": completeness,

        "price_anomaly": detect_price_anomaly(
            seller_price,
            competitors
        ),

        "price_simulation": [
            simulate_price(price, competitors)
            for price in simulation_prices
        ] if simulation_prices is not None else []
    }
