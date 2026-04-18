from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd


def _format_currency(value: float) -> str:
    return f"Rs. {value:,.0f}"


def generate_insights(
    df: pd.DataFrame,
    tables: Dict[str, pd.DataFrame | dict],
) -> List[str]:
    expense_df = df[df["type"] == "Expense"]
    monthly_summary = tables["monthly_summary"]
    category_summary = tables["category_summary"]
    payment_summary = tables["payment_summary"]
    overspending_summary = tables["overspending_summary"]
    kpis = tables["kpis"]

    insights: List[str] = []
    insights.append(
        f"Total income is {_format_currency(kpis['total_income'])} and total expense is {_format_currency(kpis['total_expense'])}, leaving net savings of {_format_currency(kpis['net_savings'])}."
    )

    if not category_summary.empty:
        top_row = category_summary.iloc[0]
        top_share = (top_row["total_spent"] / max(expense_df["amount"].sum(), 1)) * 100
        insights.append(
            f"The highest spending category is {top_row['category']} at {_format_currency(float(top_row['total_spent']))}, which contributes {top_share:.1f}% of all expenses."
        )

    if not monthly_summary.empty:
        peak_row = monthly_summary.sort_values("Expense", ascending=False).iloc[0]
        low_row = monthly_summary.sort_values("Expense", ascending=True).iloc[0]
        insights.append(
            f"Peak spending happened in {peak_row['year_month']} with {_format_currency(float(peak_row['Expense']))}, while the most controlled month was {low_row['year_month']} with {_format_currency(float(low_row['Expense']))}."
        )

    if not payment_summary.empty:
        payment_row = payment_summary.iloc[0]
        insights.append(
            f"The most used payment method is {payment_row['payment_method']}, covering {int(payment_row['transactions'])} transactions worth {_format_currency(float(payment_row['total_amount']))}."
        )

    weekend_spend = expense_df.loc[expense_df["is_weekend"], "amount"].sum()
    weekday_spend = expense_df.loc[~expense_df["is_weekend"], "amount"].sum()
    if weekend_spend > weekday_spend / 2:
        insights.append(
            f"Weekend spending is noticeably high at {_format_currency(float(weekend_spend))}; this is a strong signal for lifestyle-driven costs such as dining, entertainment, or travel."
        )

    if not overspending_summary.empty:
        latest_alert = overspending_summary.sort_values("year_month").iloc[-1]
        insights.append(
            f"Overspending alerts were detected in {len(overspending_summary)} month-category combinations. A recent alert is {latest_alert['category']} in {latest_alert['year_month']}, overshooting budget by {_format_currency(float(max(latest_alert['variance'], 0)))}."
        )
    else:
        insights.append("No budget breaches were detected, which suggests spending is staying within the configured limits.")

    insights.append(
        f"The overall savings rate is {kpis['savings_rate']:.1f}%. In interviews, you can present this as a decision-support metric that summarizes financial health."
    )
    return insights


def write_insights_report(insights: List[str], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    lines = ["Expense Tracker Insight Report", "=" * 32, ""]
    lines.extend(f"{index}. {insight}" for index, insight in enumerate(insights, start=1))
    lines.extend(
        [
            "",
            "Suggested Actions",
            "-----------------",
            "- Review categories that breach budget in consecutive months.",
            "- Compare weekend vs weekday spending to identify discretionary costs.",
            "- Use monthly savings rate as a KPI in dashboards and placement discussions.",
        ]
    )
    destination.write_text("\n".join(lines), encoding="utf-8")

