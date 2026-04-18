# Expense Tracker App using Data Science

An industry-oriented Expense Tracker project built for students who want a strong GitHub portfolio project for Data Analyst, Business Analyst, and Financial Analyst roles. The project uses synthetic data and optional user input to simulate how modern FinTech products track, analyze, and visualize financial behaviour.

## Problem Statement

Raw transaction logs are hard to interpret. Users and businesses need a simple way to:

- track daily expenses and income
- understand category-wise spending
- monitor monthly financial trends
- detect overspending against budgets
- turn data into decisions

## Solution

This project creates a complete analytics pipeline and dashboard that:

- generates realistic synthetic expense data
- cleans and prepares the data for analysis
- calculates category, monthly, weekday, and payment-method summaries
- detects budget breaches and trend-based overspending
- generates charts, reports, and rule-based insights
- provides a polished Streamlit dashboard for demo-ready presentation

## Features

- Synthetic financial dataset generation
- Manual transaction entry and CSV upload
- Data cleaning and feature engineering with Pandas
- Exploratory data analysis and business insights
- Monthly income vs expense vs savings tracking
- Budget monitoring with overspending alerts
- Portfolio-ready Streamlit dashboard UI
- Interview and GitHub documentation included

## Tech Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Plotly
- Streamlit

## Project Structure

```text
Expense-Tracker-App/
│
├── data/
├── notebooks/
├── src/
├── outputs/
├── images/
├── .streamlit/
├── app.py
├── main.py
├── PROJECT_GUIDE.md
├── INTERVIEW_PREP.md
├── README.md
├── requirements.txt
└── .gitignore
```

## How To Run

1. Create a virtual environment.
2. Install dependencies.
3. Run the pipeline.
4. Launch the dashboard.

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
streamlit run app.py
```

## Expected Outputs

- `data/synthetic_expenses.csv`
- `data/cleaned_expenses.csv`
- `outputs/monthly_summary.csv`
- `outputs/category_summary.csv`
- `outputs/payment_summary.csv`
- `outputs/overspending_summary.csv`
- `outputs/insights_report.txt`
- charts saved inside `images/`

## Dashboard Preview Assets

Run `python main.py` once before opening the README on GitHub so the chart images are generated.

### Category-Wise Spending

![Category Spend](images/category_spend.png)

### Monthly Financial Trend

![Monthly Trend](images/monthly_trend.png)

### Budget vs Actual

![Budget Comparison](images/budget_vs_actual.png)

## Business Value

- Helps individuals control lifestyle spending and improve savings habits
- Helps startups and SMEs monitor recurring operational expenses
- Demonstrates decision-support analytics similar to FinTech and budgeting products
- Shows end-to-end ownership: data creation, cleaning, analysis, visualization, and storytelling

## Documentation

- Project walkthrough: [PROJECT_GUIDE.md](PROJECT_GUIDE.md)
- Interview preparation: [INTERVIEW_PREP.md](INTERVIEW_PREP.md)

## Suggested GitHub Repo Details

- Repo name: `expense-tracker-data-science-app`
- Description: `A data science and Streamlit project that simulates expense tracking, financial analysis, budget monitoring, and interactive dashboards using synthetic data.`
- Topics: `python`, `pandas`, `streamlit`, `data-analysis`, `financial-analysis`, `expense-tracker`, `plotly`, `matplotlib`, `portfolio-project`
