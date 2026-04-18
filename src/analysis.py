from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd

from src.config import CATEGORY_BUDGETS, WEEKDAY_ORDER


def _safe_get(mapping: dict, key: str) -> float:
    return float(mapping.get(key, 0.0))


def build_analysis_tables(df: pd.DataFrame) -> Dict[str, pd.DataFrame | dict]:
    working_df = df.copy()
    expense_df = working_df[working_df["type"] == "Expense"].copy()
    income_df = working_df[working_df["type"] == "Income"].copy()

    monthly_summary = (
        working_df.groupby(["year_month", "type"], as_index=False)["amount"]
        .sum()
        .pivot(index="year_month", columns="type", values="amount")
        .fillna(0)
        .reset_index()
        .rename_axis(None, axis=1)
    )
    for column in ["Expense", "Income"]:
        if column not in monthly_summary.columns:
            monthly_summary[column] = 0.0
    monthly_summary["net_savings"] = monthly_summary["Income"] - monthly_summary["Expense"]
    monthly_summary["savings_rate"] = np.where(
        monthly_summary["Income"] > 0,
        (monthly_summary["net_savings"] / monthly_summary["Income"]) * 100,
        0,
    )

    category_summary = (
        expense_df.groupby("category", as_index=False)
        .agg(total_spent=("amount", "sum"), average_spent=("amount", "mean"), transactions=("amount", "count"))
        .sort_values("total_spent", ascending=False)
        .reset_index(drop=True)
    )
    category_summary["budget_limit"] = category_summary["category"].map(CATEGORY_BUDGETS).fillna(0)

    payment_summary = (
        working_df.groupby("payment_method", as_index=False)
        .agg(total_amount=("amount", "sum"), transactions=("amount", "count"))
        .sort_values("total_amount", ascending=False)
        .reset_index(drop=True)
    )

    weekday_summary = (
        expense_df.groupby("weekday", observed=False, as_index=False)
        .agg(total_spent=("amount", "sum"), transactions=("amount", "count"))
        .sort_values("weekday")
    )
    weekday_summary["weekday"] = pd.Categorical(weekday_summary["weekday"], categories=WEEKDAY_ORDER, ordered=True)
    weekday_summary = weekday_summary.sort_values("weekday").reset_index(drop=True)

    budget_summary = (
        expense_df.groupby(["year_month", "category"], as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "actual_spend"})
    )
    budget_summary["budget_limit"] = budget_summary["category"].map(CATEGORY_BUDGETS).fillna(0)
    budget_summary["variance"] = budget_summary["actual_spend"] - budget_summary["budget_limit"]
    budget_summary["over_budget"] = budget_summary["variance"] > 0
    budget_summary["previous_3_month_avg"] = (
        budget_summary.sort_values("year_month")
        .groupby("category")["actual_spend"]
        .transform(lambda series: series.shift(1).rolling(3, min_periods=1).mean())
    )
    budget_summary["trend_alert"] = (
        budget_summary["previous_3_month_avg"].notna()
        & (budget_summary["actual_spend"] > budget_summary["previous_3_month_avg"] * 1.2)
    )
    overspending_summary = budget_summary[budget_summary["over_budget"] | budget_summary["trend_alert"]].copy()
    overspending_summary = overspending_summary.sort_values(["year_month", "variance"], ascending=[True, False])

    latest_budget_view = (
        budget_summary.sort_values("year_month")
        .groupby("category", as_index=False)
        .tail(1)
        .sort_values("actual_spend", ascending=False)
        .reset_index(drop=True)
    )

    total_income = float(income_df["amount"].sum())
    total_expense = float(expense_df["amount"].sum())
    net_savings = total_income - total_expense
    savings_rate = (net_savings / total_income * 100) if total_income else 0.0

    top_category = category_summary.iloc[0]["category"] if not category_summary.empty else "N/A"
    top_payment_method = payment_summary.iloc[0]["payment_method"] if not payment_summary.empty else "N/A"
    peak_month = (
        monthly_summary.sort_values("Expense", ascending=False).iloc[0]["year_month"]
        if not monthly_summary.empty
        else "N/A"
    )
    average_monthly_expense = monthly_summary["Expense"].mean() if "Expense" in monthly_summary else 0.0

    kpis = {
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_savings": round(net_savings, 2),
        "savings_rate": round(savings_rate, 2),
        "average_monthly_expense": round(float(average_monthly_expense), 2),
        "top_category": top_category,
        "top_payment_method": top_payment_method,
        "peak_expense_month": peak_month,
        "over_budget_instances": int(overspending_summary["over_budget"].sum()) if not overspending_summary.empty else 0,
        "trend_alert_instances": int(overspending_summary["trend_alert"].sum()) if not overspending_summary.empty else 0,
        "weekend_spend_share": round(
            (
                expense_df.loc[expense_df["is_weekend"], "amount"].sum()
                / max(expense_df["amount"].sum(), 1)
                * 100
            ),
            2,
        ),
    }

    return {
        "monthly_summary": monthly_summary,
        "category_summary": category_summary,
        "payment_summary": payment_summary,
        "weekday_summary": weekday_summary,
        "budget_summary": budget_summary,
        "overspending_summary": overspending_summary,
        "latest_budget_view": latest_budget_view,
        "kpis": kpis,
    }

