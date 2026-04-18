from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from src.config import CATEGORY_BUDGETS, DATA_DIR, IMAGE_DIR, OUTPUT_DIR, WEEKDAY_ORDER


REQUIRED_COLUMNS = [
    "transaction_id",
    "date",
    "category",
    "description",
    "amount",
    "payment_method",
    "merchant",
    "city",
    "type",
]


def ensure_directories(paths: Iterable[Path] | None = None) -> None:
    for path in paths or [DATA_DIR, OUTPUT_DIR, IMAGE_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def clean_expense_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned.columns = [column.strip().lower().replace(" ", "_") for column in cleaned.columns]

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in cleaned.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    cleaned = cleaned.drop_duplicates()
    cleaned = cleaned.dropna(subset=["date", "category", "amount", "type"])

    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    cleaned["category"] = cleaned["category"].astype(str).str.strip().str.title()
    cleaned["description"] = cleaned["description"].astype(str).str.strip()
    cleaned["payment_method"] = cleaned["payment_method"].astype(str).str.strip().str.title()
    cleaned["merchant"] = cleaned["merchant"].astype(str).str.strip().str.title()
    cleaned["city"] = cleaned["city"].astype(str).str.strip().str.title()
    cleaned["type"] = cleaned["type"].astype(str).str.strip().str.title()

    cleaned = cleaned.dropna(subset=["date", "amount"])
    cleaned = cleaned[cleaned["amount"] > 0].copy()

    cleaned["year"] = cleaned["date"].dt.year
    cleaned["month"] = cleaned["date"].dt.month
    cleaned["month_name"] = cleaned["date"].dt.month_name()
    cleaned["year_month"] = cleaned["date"].dt.to_period("M").astype(str)
    cleaned["day"] = cleaned["date"].dt.day
    cleaned["weekday"] = pd.Categorical(cleaned["date"].dt.day_name(), categories=WEEKDAY_ORDER, ordered=True)
    cleaned["is_weekend"] = cleaned["date"].dt.dayofweek >= 5
    cleaned["budget_limit"] = cleaned["category"].map(CATEGORY_BUDGETS).fillna(0)
    cleaned["signed_amount"] = cleaned["amount"].where(cleaned["type"] == "Income", -cleaned["amount"])

    cleaned = cleaned.sort_values(["date", "transaction_id"]).reset_index(drop=True)
    return cleaned


def load_dataset(path: Path | str) -> pd.DataFrame:
    return pd.read_csv(path)

