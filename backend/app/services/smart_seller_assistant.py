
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
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

seller_data = pd.read_csv(
    ARTIFACTS_DIR / "similar_cars_data.csv",
    engine="c"
)

seller_matrix = load_npz(
    ARTIFACTS_DIR / "seller_matrix.npz"
)

seller_artifacts = joblib.load(
    ARTIFACTS_DIR / "seller_preprocessing.pkl"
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
# Helper: Check Missing Values
# ==========================================

def is_missing(value):
    if value is None:
        return True

    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass

    return str(value).strip().lower() in ["", "unknown", "none", "nan"]


# ==========================================
# Validate Seller Input
# ==========================================

def validate_seller_input(seller_input):

    errors = []

    if not isinstance(seller_input, dict):
        return ["Seller input must be a dictionary"]

    required_fields = [
        "manufacturer",
        "model",
        "year",
        "mileage",
        "price"
    ]

    for col in required_fields:
        value = seller_input.get(col)

        if is_missing(value):
            errors.append(f"{col} is required")

    if errors:
        return errors

    try:
        year = int(seller_input["year"])
        mileage = float(seller_input["mileage"])
        price = float(seller_input["price"])

        if not 1886 <= year <= pd.Timestamp.now().year + 1:
            errors.append("Invalid year")

        if not np.isfinite(mileage) or mileage < 0:
            errors.append("Invalid mileage")

        if not np.isfinite(price) or price <= 0:
            errors.append("Invalid price")

    except (TypeError, ValueError):
        errors.append("Year, mileage and price must be valid numbers")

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

    # Add missing required preprocessing columns
    required_columns = (
        old_numerical_features
        + seller_categorical_features
        + seller_binary_features
    )

    for col in required_columns:
        if col not in car.columns:
            car[col] = np.nan

    # Handle numerical missing values
    for col in ["engine_size", "cylinders", "gears"]:

        car[col] = pd.to_numeric(
            car[col],
            errors="coerce"
        )

        car[col + "_missing"] = (
            car[col].isna().astype(int)
        )

        median_value = seller_medians.get(
            col,
            seller_data[col].median()
        )

        car[col] = car[col].fillna(median_value)

    # Ensure numerical columns are numeric
    for col in old_numerical_features:
        car[col] = pd.to_numeric(
            car[col],
            errors="coerce"
        )

    # Handle other numerical missing values
    for col in old_numerical_features:
        if col != "price":
            median_value = seller_medians.get(
                col,
                seller_data[col].median()
            )
            car[col] = car[col].fillna(median_value)

    # Keep the exact training feature order
    scaled = seller_scaler.transform(
        car[old_numerical_features]
    )

    # Remove price feature from similarity calculation
    scaled = np.delete(
        scaled,
        price_index,
        axis=1
    ).astype(np.float32)

    # Prepare categorical features
    for col in seller_categorical_features:
        car[col] = car[col].fillna("Unknown").astype(str)

    encoded = seller_encoder.transform(
        car[seller_categorical_features]
    )

    # Apply feature weights
    weighted_num = csr_matrix(
        scaled * seller_num_weights
    )

    weighted_cat = encoded.multiply(
        np.array(seller_cat_weights, dtype=np.float32)
    )

    weighted_binary = csr_matrix(
        car[seller_binary_features]
        .fillna(0)
        .to_numpy(dtype=np.float32)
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

        if (
            col == "gears"
            and seller_input.get("transmission_type") == "CVT"
        ):
            continue

        total_weight += weight

        value = seller_input.get(col)

        if is_missing(value):
            missing_fields.append(col)
        else:
            score += weight

    if total_weight == 0:
        return {
            "score": 0,
            "missing_fields": missing_fields
        }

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

    percentage = (
        cheaper / len(competitors)
    ) * 100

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

    if not isinstance(top_n, int) or top_n < 1:
        return {"errors": ["top_n must be a positive integer"]}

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

    prices = competitors["price"].dropna()

    if prices.empty:
        return {
            "message": "Competitors found, but no valid prices available",
            "listing_completeness": completeness
        }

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
                cheaper / len(prices) * 100,
                2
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

