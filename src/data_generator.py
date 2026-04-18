from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd

from src.config import CITIES, DESCRIPTION_TEMPLATES, EXPENSE_CATEGORIES, INCOME_CATEGORIES, MERCHANTS, PAYMENT_METHODS


@dataclass(frozen=True)
class GenerationConfig:
    seed: int = 42
    start_date: str = "2025-01-01"
    months: int = 12


def _days_in_month(year: int, month: int) -> int:
    return pd.Period(f"{year}-{month:02d}").days_in_month


def _random_date_in_month(rng: np.random.Generator, month_start: pd.Timestamp, preferred_days: tuple[int, int]) -> pd.Timestamp:
    start_day, end_day = preferred_days
    end_day = min(end_day, _days_in_month(month_start.year, month_start.month))
    day = int(rng.integers(start_day, end_day + 1))
    return month_start + pd.Timedelta(days=day - 1)


def _pick_payment_method(category: str, rng: np.random.Generator) -> str:
    if category == "Rent":
        return "Net Banking"
    if category in {"Subscriptions", "Travel"}:
        return rng.choice(["Credit Card", "Debit Card", "UPI"], p=[0.5, 0.2, 0.3])
    if category in {"Food", "Groceries", "Transport"}:
        return rng.choice(["UPI", "Cash", "Debit Card"], p=[0.55, 0.15, 0.3])
    if category in {"Salary", "Freelance", "Bonus", "Refund"}:
        return "Net Banking"
    return rng.choice(PAYMENT_METHODS)


def _amount_ranges() -> Dict[str, tuple[int, int]]:
    return {
        "Rent": (18000, 26000),
        "Groceries": (250, 1800),
        "Food": (120, 850),
        "Transport": (80, 900),
        "Utilities": (400, 2200),
        "Entertainment": (250, 2200),
        "Shopping": (500, 4500),
        "Healthcare": (300, 3200),
        "Education": (500, 3600),
        "Travel": (1500, 9000),
        "Subscriptions": (149, 1299),
        "Salary": (65000, 90000),
        "Freelance": (5000, 16000),
        "Bonus": (8000, 25000),
        "Refund": (300, 4000),
    }


def _seasonality_multiplier(category: str, date_value: pd.Timestamp) -> float:
    multiplier = 1.0
    if date_value.dayofweek >= 5 and category in {"Food", "Entertainment", "Travel"}:
        multiplier *= 1.25
    if date_value.month in {10, 11, 12} and category in {"Shopping", "Travel", "Entertainment"}:
        multiplier *= 1.35
    if date_value.month in {5, 6} and category == "Travel":
        multiplier *= 1.25
    if date_value.month in {1, 6, 12} and category == "Education":
        multiplier *= 1.15
    return multiplier


def _weighted_expense_category(rng: np.random.Generator, month: int) -> str:
    categories = [
        "Groceries",
        "Food",
        "Transport",
        "Utilities",
        "Entertainment",
        "Shopping",
        "Healthcare",
        "Education",
        "Travel",
    ]
    weights = np.array([0.24, 0.23, 0.16, 0.08, 0.08, 0.09, 0.05, 0.04, 0.03], dtype=float)
    if month in {10, 11, 12}:
        weights[categories.index("Shopping")] += 0.05
        weights[categories.index("Travel")] += 0.03
    if month in {5, 6}:
        weights[categories.index("Travel")] += 0.04
    weights = weights / weights.sum()
    return str(rng.choice(categories, p=weights))


def _build_record(
    record_id: int,
    date_value: pd.Timestamp,
    category: str,
    txn_type: str,
    amount: float,
    rng: np.random.Generator,
) -> Dict[str, object]:
    merchant = str(rng.choice(MERCHANTS[category]))
    description = DESCRIPTION_TEMPLATES[category]
    return {
        "transaction_id": f"TXN-{record_id:05d}",
        "date": date_value.strftime("%Y-%m-%d"),
        "category": category,
        "description": description,
        "amount": round(amount, 2),
        "payment_method": _pick_payment_method(category, rng),
        "merchant": merchant,
        "city": str(rng.choice(CITIES)),
        "type": txn_type,
    }


def generate_synthetic_expenses(config: GenerationConfig | None = None) -> pd.DataFrame:
    config = config or GenerationConfig()
    rng = np.random.default_rng(config.seed)
    amount_ranges = _amount_ranges()
    records: List[Dict[str, object]] = []
    record_id = 1

    month_starts = pd.date_range(start=config.start_date, periods=config.months, freq="MS")

    for month_start in month_starts:
        month_start = pd.Timestamp(month_start)

        salary_date = _random_date_in_month(rng, month_start, (1, 3))
        salary_amount = float(rng.integers(*amount_ranges["Salary"]))
        records.append(_build_record(record_id, salary_date, "Salary", "Income", salary_amount, rng))
        record_id += 1

        if rng.random() < 0.65:
            freelance_date = _random_date_in_month(rng, month_start, (8, 26))
            freelance_amount = float(rng.integers(*amount_ranges["Freelance"]))
            records.append(_build_record(record_id, freelance_date, "Freelance", "Income", freelance_amount, rng))
            record_id += 1

        if month_start.month in {3, 6, 10, 12}:
            bonus_date = _random_date_in_month(rng, month_start, (10, 22))
            bonus_amount = float(rng.integers(*amount_ranges["Bonus"]))
            records.append(_build_record(record_id, bonus_date, "Bonus", "Income", bonus_amount, rng))
            record_id += 1

        rent_date = _random_date_in_month(rng, month_start, (1, 5))
        rent_amount = float(rng.integers(*amount_ranges["Rent"]))
        records.append(_build_record(record_id, rent_date, "Rent", "Expense", rent_amount, rng))
        record_id += 1

        utility_transactions = int(rng.integers(1, 3))
        for _ in range(utility_transactions):
            utility_date = _random_date_in_month(rng, month_start, (5, 26))
            utility_amount = float(rng.integers(*amount_ranges["Utilities"]))
            records.append(_build_record(record_id, utility_date, "Utilities", "Expense", utility_amount, rng))
            record_id += 1

        subscription_transactions = int(rng.integers(1, 3))
        for _ in range(subscription_transactions):
            subscription_date = _random_date_in_month(rng, month_start, (2, 28))
            subscription_amount = float(rng.integers(*amount_ranges["Subscriptions"]))
            records.append(_build_record(record_id, subscription_date, "Subscriptions", "Expense", subscription_amount, rng))
            record_id += 1

        random_expense_count = int(rng.integers(30, 48))
        for _ in range(random_expense_count):
            category = _weighted_expense_category(rng, month_start.month)
            transaction_date = _random_date_in_month(rng, month_start, (1, _days_in_month(month_start.year, month_start.month)))

            low, high = amount_ranges[category]
            base_amount = float(rng.integers(low, high + 1))
            seasonal_amount = base_amount * _seasonality_multiplier(category, transaction_date)

            if category == "Food" and transaction_date.day >= 24:
                seasonal_amount *= 1.12
            if category == "Shopping" and transaction_date.month in {10, 11, 12}:
                seasonal_amount *= 1.18

            records.append(_build_record(record_id, transaction_date, category, "Expense", seasonal_amount, rng))
            record_id += 1

        refund_count = int(rng.integers(0, 2))
        for _ in range(refund_count):
            refund_date = _random_date_in_month(rng, month_start, (10, 28))
            refund_amount = float(rng.integers(*amount_ranges["Refund"]))
            records.append(_build_record(record_id, refund_date, "Refund", "Income", refund_amount, rng))
            record_id += 1

    df = pd.DataFrame(records)
    df = df.sort_values("date").reset_index(drop=True)
    return df
