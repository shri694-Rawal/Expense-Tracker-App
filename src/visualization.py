from __future__ import annotations

from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import CHART_COLORS, CHART_PATHS


sns.set_theme(style="whitegrid")


def _finalize_plot(path, title: str) -> None:
    plt.title(title, fontsize=16, fontweight="bold", color=CHART_COLORS["ink"])
    plt.tight_layout()
    plt.savefig(path, dpi=220, bbox_inches="tight")
    plt.close()


def create_visuals(tables: Dict[str, pd.DataFrame | dict]) -> None:
    category_summary = tables["category_summary"]
    monthly_summary = tables["monthly_summary"]
    payment_summary = tables["payment_summary"]
    weekday_summary = tables["weekday_summary"]
    latest_budget_view = tables["latest_budget_view"]

    plt.figure(figsize=(12, 6))
    sns.barplot(data=category_summary, x="category", y="total_spent", hue="category", palette="crest", legend=False)
    plt.xticks(rotation=35, ha="right")
    plt.xlabel("Category")
    plt.ylabel("Total Spend (Rs.)")
    _finalize_plot(CHART_PATHS["category_spend"], "Category-Wise Spending")

    plt.figure(figsize=(8, 8))
    colors = [CHART_COLORS["teal"], CHART_COLORS["coral"], CHART_COLORS["amber"], CHART_COLORS["leaf"], CHART_COLORS["slate"]]
    plt.pie(
        category_summary["total_spent"].head(5),
        labels=category_summary["category"].head(5),
        autopct="%1.1f%%",
        startangle=120,
        colors=colors,
        wedgeprops={"width": 0.42, "edgecolor": "white"},
    )
    plt.axis("equal")
    _finalize_plot(CHART_PATHS["expense_mix"], "Top Expense Mix")

    plt.figure(figsize=(12, 6))
    plt.plot(monthly_summary["year_month"], monthly_summary["Expense"], marker="o", linewidth=2.5, color=CHART_COLORS["coral"], label="Expense")
    plt.plot(monthly_summary["year_month"], monthly_summary["Income"], marker="o", linewidth=2.5, color=CHART_COLORS["teal"], label="Income")
    plt.plot(monthly_summary["year_month"], monthly_summary["net_savings"], marker="o", linewidth=2, color=CHART_COLORS["amber"], label="Savings")
    plt.xticks(rotation=35, ha="right")
    plt.xlabel("Month")
    plt.ylabel("Amount (Rs.)")
    plt.legend()
    _finalize_plot(CHART_PATHS["monthly_trend"], "Monthly Income vs Expense vs Savings")

    plt.figure(figsize=(10, 6))
    sns.barplot(data=payment_summary, x="payment_method", y="transactions", hue="payment_method", palette="mako", legend=False)
    plt.xticks(rotation=20, ha="right")
    plt.xlabel("Payment Method")
    plt.ylabel("Transactions")
    _finalize_plot(CHART_PATHS["payment_mix"], "Payment Method Usage")

    plt.figure(figsize=(10, 6))
    sns.lineplot(data=weekday_summary, x="weekday", y="total_spent", marker="o", linewidth=2.5, color=CHART_COLORS["leaf"])
    plt.xticks(rotation=20, ha="right")
    plt.xlabel("Weekday")
    plt.ylabel("Expense Amount (Rs.)")
    _finalize_plot(CHART_PATHS["weekday_pattern"], "Weekday Spending Pattern")

    plt.figure(figsize=(12, 6))
    x_positions = range(len(latest_budget_view))
    plt.bar(x_positions, latest_budget_view["budget_limit"], color=CHART_COLORS["sand"], label="Budget")
    plt.bar(x_positions, latest_budget_view["actual_spend"], color=CHART_COLORS["rose"], alpha=0.85, label="Actual")
    plt.xticks(list(x_positions), latest_budget_view["category"], rotation=35, ha="right")
    plt.xlabel("Category")
    plt.ylabel("Amount (Rs.)")
    plt.legend()
    _finalize_plot(CHART_PATHS["budget_vs_actual"], "Latest Month Budget vs Actual")
