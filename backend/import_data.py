"""
One-time script: imports cars_recommendation.csv into PostgreSQL.

Usage:
    cd backend
    python import_data.py
"""

import os
import sys
import time
import math
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/carhub_ai",
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "artifacts" / "cars_recommendation.csv"

CHUNK_SIZE = 10_000

# Columns we want to import and their DB types
COLUMN_MAP = {
    "manufacturer":         "object",
    "model":                "object",
    "year":                 "float32",
    "price":                "float32",
    "mileage":              "float32",
    "engine":               "object",
    "transmission":         "object",
    "drivetrain":           "object",
    "fuel_type":            "object",
    "mpg":                  "object",
    "exterior_color":       "object",
    "interior_color":       "object",
    "accident_status":      "object",
    "accidents_or_damage":  "float32",
    "one_owner":            "float32",
    "personal_use_only":    "float32",
    "seller_name":          "object",
    "seller_rating":        "float32",
    "driver_rating":        "float32",
    "driver_reviews_num":   "float32",
    "car_age":              "float32",
    "price_drop":           "float32",
    "mileage_missing":      "float32",
    "mileage_needs_review": "float32",
}


def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    # Keep only columns that exist in the CSV
    existing = [c for c in COLUMN_MAP if c in df.columns]
    df = df[existing].copy()

    # Convert numeric types — cast NaN-safe
    for col, dtype in COLUMN_MAP.items():
        if col not in df.columns:
            df[col] = None
            continue
        if dtype != "object":
            df[col] = pd.to_numeric(df[col], errors="coerce")
            # year → int (nullable)
            if col == "year":
                df[col] = df[col].where(df[col].notna(), None)
                df[col] = df[col].apply(lambda v: int(v) if v is not None and not math.isnan(v) else None)

    # Force all numeric columns to float64 — prevents bool/int type mismatches in psycopg2
    for col, dtype in COLUMN_MAP.items():
        if col in df.columns and dtype != "object" and col != "year":
            df[col] = df[col].astype("float64")

    # Replace pandas NA with None for psycopg2
    df = df.where(pd.notna(df), None)
    return df


def main() -> None:
    if not DATA_PATH.exists():
        print(f"ERROR: CSV not found at {DATA_PATH}")
        sys.exit(1)

    engine = create_engine(DATABASE_URL, echo=False)

    # Verify connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("Connected to PostgreSQL ✓")
    except Exception as exc:
        print(f"ERROR: Cannot connect to database.\n{exc}")
        sys.exit(1)

    # Truncate existing data
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE cars RESTART IDENTITY"))
    print("Table truncated — importing fresh data...")

    # Count rows for progress
    total_rows = sum(1 for _ in open(DATA_PATH, encoding="utf-8")) - 1
    total_chunks = math.ceil(total_rows / CHUNK_SIZE)
    print(f"Total rows: {total_rows:,} | Chunk size: {CHUNK_SIZE:,} | Chunks: {total_chunks}")

    start = time.time()
    imported = 0

    for i, chunk in enumerate(
        pd.read_csv(DATA_PATH, chunksize=CHUNK_SIZE, low_memory=True),
        start=1,
    ):
        df = clean_df(chunk)
        df.to_sql(
            "cars",
            con=engine,
            if_exists="append",
            index=False,
            method="multi",
        )
        imported += len(df)
        elapsed = time.time() - start
        rate = imported / elapsed if elapsed > 0 else 0
        eta = (total_rows - imported) / rate if rate > 0 else 0
        print(
            f"  Chunk {i}/{total_chunks} | "
            f"{imported:>9,} rows | "
            f"{rate:,.0f} rows/s | "
            f"ETA {eta:.0f}s"
        )

    elapsed = time.time() - start
    print(f"\nDone! Imported {imported:,} cars in {elapsed:.1f}s")


if __name__ == "__main__":
    main()
