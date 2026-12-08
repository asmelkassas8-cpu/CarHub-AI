
from pathlib import Path
import re

import xgboost as xgb
import joblib
import pandas as pd
import numpy as np

from scipy.sparse import csr_matrix, hstack


# ==========================================
# 1. Load Model and Preprocessing Artifacts
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

MODEL_PATH = ARTIFACTS_DIR / "car_price_xgboost.json"
PREPROCESSOR_PATH = ARTIFACTS_DIR / "car_preprocessing.pkl"

model = None
preprocessing = None

def _load_artifacts():
    global model, preprocessing
    if model is None:
        m = xgb.XGBRegressor()
        m.load_model(MODEL_PATH)
        model = m
        preprocessing = joblib.load(PREPROCESSOR_PATH)


# ==========================================
# 2. Engine Processing
# ==========================================

def process_engine(df):
    df = df.copy()

    engine = df["engine"].fillna("Unknown").astype(str)

    df["engine_size"] = pd.to_numeric(
        engine.str.extract(
            r"(\d+(?:\.\d+)?)\s*L\b",
            flags=re.IGNORECASE
        )[0],
        errors="coerce"
    )

    pattern1 = engine.str.extract(
        r"\b[IVWH][\s-]?(\d{1,2})\b",
        flags=re.IGNORECASE
    )[0]

    pattern2 = engine.str.extract(
        r"\b(\d{1,2})\s+Cylinders?\b",
        flags=re.IGNORECASE
    )[0]

    df["cylinders"] = pd.to_numeric(
        pattern1.fillna(pattern2),
        errors="coerce"
    )

    df["turbo"] = engine.str.contains(
        r"\b(?:Turbo(?:charged)?|EcoBoost)\b",
        case=False,
        regex=True
    ).astype(int)

    df["is_supercharged"] = engine.str.contains(
        r"\bSupercharged\b",
        case=False,
        regex=True
    ).astype(int)

    df["is_hybrid"] = engine.str.contains(
        r"\bHybrid\b",
        case=False,
        regex=True
    ).astype(int)

    df["is_electric"] = engine.str.contains(
        r"\bElectric\b",
        case=False,
        regex=True
    ).astype(int)

    return df


# ==========================================
# 3. Transmission Processing
# ==========================================

def process_transmission(df):
    df = df.copy()

    t = (
        df["transmission"]
        .fillna("Unknown")
        .astype(str)
        .str.upper()
        .str.strip()
    )

    df["gears"] = pd.to_numeric(
        t.str.extract(
            r"\b(\d{1,2})\s*[- ]?\s*(?:SPEED|SPD)\b"
        )[0],
        errors="coerce"
    )

    conditions = [
        t.str.contains(r"\b(?:CVT|IVT|CONTINUOUSLY VARIABLE)\b"),
        t.str.contains(r"\b(?:DCT|DSG|DUAL[- ]CLUTCH)\b"),
        t.str.contains(r"\b(?:MANUAL|M/T)\b"),
        t.str.contains(
            r"\b(?:AUTOMATIC|AUTO|A/T|SHIFTRONIC|TIPTRONIC|SELECTSHIFT|SLCTSHFT)\b"
        )
    ]

    choices = ["CVT", "DCT", "Manual", "Automatic"]

    df["transmission_type"] = np.select(
        conditions,
        choices,
        default="Unknown"
    )

    return df


# ==========================================
# 4. Fuel Type Processing
# ==========================================

def process_fuel_type(df):
    df = df.copy()

    fuel_mapping = {
        "Gasoline": "Gasoline",
        "Gasoline Fuel": "Gasoline",
        "Regular Unleaded": "Gasoline",
        "Premium Unleaded": "Gasoline",
        "Premium": "Gasoline",
        "Premium (Required)": "Gasoline",
        "Gas": "Gasoline",
        "G": "Gasoline",
        "Diesel": "Diesel",
        "Diesel Fuel": "Diesel",
        "Bio Diesel": "Diesel",
        "Biodiesel": "Diesel",
        "Hybrid": "Hybrid",
        "Hybrid Fuel": "Hybrid",
        "Gasoline/Mild Electric Hybrid": "Hybrid",
        "Gas/Electric Hybrid": "Hybrid",
        "Plug-In Hybrid": "Plug-In Hybrid",
        "PHEV": "Plug-In Hybrid",
        "Plug-In Electric/Gas": "Plug-In Hybrid",
        "Electric": "Electric",
        "Electric Fuel System": "Electric",
        "E85 Flex Fuel": "Flex Fuel",
        "Flexible Fuel": "Flex Fuel",
        "Flex Fuel": "Flex Fuel",
        "Flex Fuel Capability": "Flex Fuel",
        "Compressed Natural Gas": "Natural Gas",
        "Natural Gas": "Natural Gas",
        "Unknown": "Unknown",
        "Unspecified": "Unknown",
        "B": "Unknown",
        "Automatic": "Unknown",
        "Hydrogen Fuel Cell": "Other",
        "Gaseous": "Other",
        "Other": "Other",
        "Bi-Fuel": "Other"
    }

    df["fuel_type_clean"] = (
        df["fuel_type"].map(fuel_mapping).fillna("Other")
    )

    return df


# ==========================================
# 5. Drivetrain Processing
# ==========================================

def process_drivetrain(df):
    df = df.copy()

    d = (
        df["drivetrain"]
        .fillna("Unknown")
        .astype(str)
        .str.upper()
        .str.strip()
    )

    conditions = [
        d.str.contains(r"FRONT[- ]WHEEL|FWD", regex=True),
        d.str.contains(r"REAR[- ]WHEEL|RWD", regex=True),
        d.str.contains(r"ALL[- ]WHEEL|AWD", regex=True),
        d.str.contains(r"FOUR[- ]WHEEL|4WD|4X4", regex=True)
    ]

    choices = ["FWD", "RWD", "AWD", "4WD"]

    df["drivetrain_clean"] = np.select(
        conditions,
        choices,
        default="Unknown"
    )

    return df


# ==========================================
# 6. Car Price Prediction
# ==========================================

def predict_car_price(raw_car):
    _load_artifacts()

    # 1. Convert input dictionary to DataFrame
    if isinstance(raw_car, dict):
        df = pd.DataFrame([raw_car])
    elif isinstance(raw_car, pd.DataFrame):
        df = raw_car.copy()
    else:
        raise TypeError(
            "Car input must be a dictionary or pandas DataFrame."
        )

    # 2. Feature Engineering
    df = process_engine(df)
    df = process_transmission(df)
    df = process_fuel_type(df)
    df = process_drivetrain(df)

    # 3. Transmission corrections
    t = df["transmission"].fillna("").astype(str).str.upper()

    df.loc[
        t.str.contains(
            r"ECVT|ELECTRONICALLY CONTROLLED VARIABLE TRANSMISSION",
            regex=True
        ),
        "transmission_type"
    ] = "CVT"

    df.loc[
        t.str.contains(r"\bPDK\b|DOPPELKUPPLUNG", regex=True),
        "transmission_type"
    ] = "DCT"

    # 4. Engine missing indicators
    df["engine_info_missing"] = (
        df["engine"].fillna("Unknown").astype(str)
        .str.strip().str.lower().eq("unknown").astype(int)
    )

    df["engine_size_missing"] = df["engine_size"].isna().astype(int)

    invalid_size = df["engine_size"] > 10
    df.loc[invalid_size, "engine_size_missing"] = 1
    df.loc[invalid_size, "engine_size"] = np.nan

    df["engine_size"] = df["engine_size"].fillna(
        preprocessing["size_median"]
    )

    # 5. Correct cylinders
    engine_clean = (
        df["engine"].fillna("").astype(str)
        .str.replace(
            r"\b\d+\s*[- ]\s*valves?\b",
            "",
            regex=True,
            flags=re.IGNORECASE
        )
    )

    cyl1 = engine_clean.str.extract(
        r"\b[VIHW]\s*(\d{1,2})\b",
        flags=re.IGNORECASE
    )[0]

    cyl2 = engine_clean.str.extract(
        r"\b(\d{1,2})[\s-]*Cyl(?:inders?)?\b",
        flags=re.IGNORECASE
    )[0]

    extracted = pd.to_numeric(
        cyl1.fillna(cyl2),
        errors="coerce"
    )

    df["cylinders_missing"] = extracted.isna().astype(int)

    df["cylinders"] = extracted.fillna(
        preprocessing["cylinders_median"]
    )

    # 6. Gears
    df["gears_missing"] = df["gears"].isna().astype(int)

    df["gears"] = df["gears"].fillna(
        preprocessing["gears_median"]
    )

    # 7. Frequency Encoding
    df["model_freq"] = (
        df["model"]
        .map(preprocessing["model_freq"])
        .fillna(0)
    )

    # 8. Scaling
    scale_cols = preprocessing["scale_features"]

    if df[scale_cols].isna().any().any():
        raise ValueError("Missing numerical values before scaling")

    df[scale_cols] = preprocessing["scaler"].transform(
        df[scale_cols]
    )

    # 9. Numerical matrix
    numerical_cols = preprocessing["numerical_features"]

    num = csr_matrix(
        df[numerical_cols].to_numpy(dtype=np.float32)
    )

    # 10. Saved encoders
    encoded = []

    for name in [
        "manufacturer_encoder",
        "transmission_encoder",
        "fuel_encoder",
        "drivetrain_encoder",
        "binary_encoder"
    ]:
        encoder = preprocessing[name]

        encoded.append(
            encoder.transform(
                df[list(encoder.feature_names_in_)]
            )
        )

    # 11. Combine features
    final = hstack([num, *encoded], format="csr")

    assert final.shape[1] == model.n_features_in_

    # 12. Prediction
    return model.predict(final)
