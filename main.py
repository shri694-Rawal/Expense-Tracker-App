from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.analysis import build_analysis_tables
from src.config import (
    CATEGORY_SUMMARY_PATH,
    CLEAN_DATA_PATH,
    INSIGHTS_REPORT_PATH,
    KPI_SUMMARY_PATH,
    MANUAL_DATA_PATH,
    MONTHLY_SUMMARY_PATH,
    OUTPUT_DIR,
    OVESPENDING_SUMMARY_PATH,
    PAYMENT_SUMMARY_PATH,
    RAW_DATA_PATH,
    TEMPLATE_DATA_PATH,
)
from src.data_generator import GenerationConfig, generate_synthetic_expenses
from src.data_processing import clean_expense_data, ensure_directories, load_dataset
from src.insights import generate_insights, write_insights_report
from src.visualization import create_visuals


def create_user_template() -> None:
    if TEMPLATE_DATA_PATH.exists():
        return
    template_df = pd.DataFrame(
        [
            {
                "transaction_id": "TXN-00001",
                "date": "2025-01-01",
                "category": "Food",
                "description": "Lunch with team",
                "amount": 350,
                "payment_method": "UPI",
                "merchant": "Cafe",
                "city": "Bengaluru",
                "type": "Expense",
            },
            {
                "transaction_id": "TXN-00002",
                "date": "2025-01-02",
                "category": "Salary",
                "description": "Monthly salary credit",
                "amount": 55000,
                "payment_method": "Net Banking",
                "merchant": "Employer",
                "city": "Bengaluru",
                "type": "Income",
            },
        ]
    )
    template_df.to_csv(TEMPLATE_DATA_PATH, index=False)


def save_analysis_outputs(tables: dict) -> None:
    tables["monthly_summary"].to_csv(MONTHLY_SUMMARY_PATH, index=False)
    tables["category_summary"].to_csv(CATEGORY_SUMMARY_PATH, index=False)
    tables["payment_summary"].to_csv(PAYMENT_SUMMARY_PATH, index=False)
    tables["overspending_summary"].to_csv(OVESPENDING_SUMMARY_PATH, index=False)
    pd.DataFrame([tables["kpis"]]).to_csv(KPI_SUMMARY_PATH, index=False)


def combine_with_manual_data(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    if not MANUAL_DATA_PATH.exists():
        return cleaned_df
    manual_df = pd.read_csv(MANUAL_DATA_PATH)
    if manual_df.empty:
        return cleaned_df
    combined = pd.concat([cleaned_df, clean_expense_data(manual_df)], ignore_index=True)
    combined = combined.drop_duplicates(subset=["transaction_id"]).sort_values(["date", "transaction_id"]).reset_index(drop=True)
    return combined


def run_pipeline(source: Path | None, seed: int, months: int, start_date: str) -> dict:
    ensure_directories()
    create_user_template()

    if source:
        raw_df = load_dataset(source)
    else:
        raw_df = generate_synthetic_expenses(GenerationConfig(seed=seed, start_date=start_date, months=months))
        raw_df.to_csv(RAW_DATA_PATH, index=False)

    cleaned_df = clean_expense_data(raw_df)
    cleaned_df = combine_with_manual_data(cleaned_df)
    cleaned_df.to_csv(CLEAN_DATA_PATH, index=False)

    tables = build_analysis_tables(cleaned_df)
    save_analysis_outputs(tables)
    create_visuals(tables)

    insights = generate_insights(cleaned_df, tables)
    write_insights_report(insights, INSIGHTS_REPORT_PATH)

    return {
        "row_count": len(cleaned_df),
        "clean_data_path": CLEAN_DATA_PATH,
        "output_dir": OUTPUT_DIR,
        "insight_count": len(insights),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Expense Tracker App pipeline")
    parser.add_argument("--source", type=str, default="", help="Optional CSV file to use instead of synthetic data.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducible synthetic data.")
    parser.add_argument("--months", type=int, default=12, help="Number of months to simulate.")
    parser.add_argument("--start-date", type=str, default="2025-01-01", help="Simulation start date in YYYY-MM-DD format.")
    args = parser.parse_args()

    source_path = Path(args.source) if args.source else None
    results = run_pipeline(source=source_path, seed=args.seed, months=args.months, start_date=args.start_date)

    print("Expense Tracker pipeline completed successfully.")
    print(f"Rows available for analysis: {results['row_count']}")
    print(f"Clean dataset saved to: {results['clean_data_path']}")
    print(f"Outputs saved to: {results['output_dir']}")
    print(f"Insights written: {results['insight_count']}")


if __name__ == "__main__":
    main()
