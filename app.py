from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from main import run_pipeline
from src.analysis import build_analysis_tables
from src.config import CATEGORY_BUDGETS, CLEAN_DATA_PATH, INSIGHTS_REPORT_PATH, MANUAL_DATA_PATH, RAW_DATA_PATH, TEMPLATE_DATA_PATH
from src.data_processing import clean_expense_data


st.set_page_config(
    page_title="Expense Intelligence Studio",
    page_icon="Rs.",
    layout="wide",
    initial_sidebar_state="expanded",
)


THEME = {
    "ink": "#16324F",
    "teal": "#1B6B6F",
    "amber": "#D97706",
    "sand": "#F4EBD9",
    "coral": "#D46A2E",
    "slate": "#31475E",
    "leaf": "#4C956C",
    "rose": "#C8553D",
    "paper": "#FFF9F0",
}


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&family=Space+Grotesk:wght@500;700&display=swap');

        :root {
            --ink: #16324F;
            --teal: #1B6B6F;
            --amber: #D97706;
            --sand: #F4EBD9;
            --coral: #D46A2E;
            --rose: #C8553D;
            --paper: #FFF9F0;
        }

        .stApp {
            font-family: 'Manrope', sans-serif;
            background:
                radial-gradient(circle at top left, rgba(27, 107, 111, 0.20), transparent 28%),
                radial-gradient(circle at top right, rgba(212, 106, 46, 0.18), transparent 30%),
                linear-gradient(135deg, #F7F1E8 0%, #F4EBD9 100%);
            color: var(--ink);
        }

        h1, h2, h3 {
            font-family: 'Space Grotesk', sans-serif !important;
            letter-spacing: -0.02em;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #13304A 0%, #1B6B6F 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }

        [data-testid="stSidebar"] * {
            color: #FDF7EF !important;
        }

        .hero-panel {
            padding: 1.8rem 1.8rem 1.6rem 1.8rem;
            border-radius: 28px;
            background:
                linear-gradient(120deg, rgba(22, 50, 79, 0.96), rgba(27, 107, 111, 0.92)),
                linear-gradient(45deg, rgba(212, 106, 46, 0.22), transparent);
            color: #FFFDF9;
            box-shadow: 0 20px 45px rgba(22, 50, 79, 0.22);
            position: relative;
            overflow: hidden;
            margin-bottom: 1rem;
            animation: floatIn 0.65s ease-out;
        }

        .hero-panel::after {
            content: "";
            position: absolute;
            width: 220px;
            height: 220px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.08);
            top: -80px;
            right: -60px;
        }

        .hero-kicker {
            display: inline-block;
            padding: 0.35rem 0.7rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.12);
            font-size: 0.85rem;
            margin-bottom: 0.8rem;
        }

        .hero-title {
            font-size: 2.2rem;
            line-height: 1.05;
            margin: 0;
        }

        .hero-copy {
            margin-top: 0.9rem;
            color: rgba(255, 253, 249, 0.88);
            max-width: 850px;
            font-size: 1rem;
        }

        .metric-card {
            background: rgba(255, 249, 240, 0.94);
            border: 1px solid rgba(22, 50, 79, 0.08);
            border-radius: 22px;
            padding: 1rem 1rem 0.95rem 1rem;
            box-shadow: 0 12px 30px rgba(22, 50, 79, 0.08);
            min-height: 124px;
        }

        .metric-label {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #5B6B7B;
        }

        .metric-value {
            font-size: 1.9rem;
            font-weight: 800;
            line-height: 1.05;
            color: var(--ink);
            margin-top: 0.35rem;
        }

        .metric-foot {
            margin-top: 0.55rem;
            font-size: 0.88rem;
            color: #526170;
        }

        .insight-card {
            background: linear-gradient(135deg, rgba(255, 249, 240, 0.96), rgba(244, 235, 217, 0.96));
            border-left: 5px solid var(--coral);
            border-radius: 18px;
            padding: 0.95rem 1rem;
            margin-bottom: 0.8rem;
            box-shadow: 0 10px 26px rgba(22, 50, 79, 0.07);
        }

        .section-label {
            font-size: 0.88rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #6B7280;
            margin-bottom: 0.2rem;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.5rem;
        }

        .stTabs [data-baseweb="tab"] {
            background: rgba(255, 249, 240, 0.75);
            border-radius: 999px;
            padding: 0.6rem 1rem;
            border: 1px solid rgba(22, 50, 79, 0.08);
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #16324F, #1B6B6F) !important;
            color: white !important;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 20px;
            overflow: hidden;
            border: 1px solid rgba(22, 50, 79, 0.08);
        }

        @keyframes floatIn {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def currency(value: float) -> str:
    return f"Rs. {value:,.0f}"


def ensure_project_dataset() -> None:
    if not CLEAN_DATA_PATH.exists():
        run_pipeline(source=None, seed=42, months=12, start_date="2025-01-01")


def load_manual_entries() -> pd.DataFrame:
    if MANUAL_DATA_PATH.exists():
        return pd.read_csv(MANUAL_DATA_PATH)
    return pd.DataFrame(columns=["transaction_id", "date", "category", "description", "amount", "payment_method", "merchant", "city", "type"])


@st.cache_data(show_spinner=False)
def load_project_dataframe() -> pd.DataFrame:
    ensure_project_dataset()
    raw_df = pd.read_csv(RAW_DATA_PATH)
    manual_df = load_manual_entries()
    combined = pd.concat([raw_df, manual_df], ignore_index=True)
    return clean_expense_data(combined)


def append_manual_transaction(record: dict) -> None:
    manual_df = load_manual_entries()
    updated_df = pd.concat([manual_df, pd.DataFrame([record])], ignore_index=True)
    updated_df.to_csv(MANUAL_DATA_PATH, index=False)


def build_metric_card(label: str, value: str, foot: str) -> str:
    return f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-foot">{foot}</div>
    </div>
    """


def build_figures(filtered_df: pd.DataFrame, tables: dict) -> dict:
    expense_df = filtered_df[filtered_df["type"] == "Expense"].copy()
    monthly_summary = tables["monthly_summary"]
    category_summary = tables["category_summary"]
    payment_summary = tables["payment_summary"]
    latest_budget_view = tables["latest_budget_view"]
    weekday_summary = tables["weekday_summary"].copy()
    weekday_summary["weekday"] = weekday_summary["weekday"].astype(str)

    line_fig = go.Figure()
    line_fig.add_trace(go.Scatter(x=monthly_summary["year_month"], y=monthly_summary["Expense"], mode="lines+markers", name="Expense", line={"color": THEME["coral"], "width": 3}))
    line_fig.add_trace(go.Scatter(x=monthly_summary["year_month"], y=monthly_summary["Income"], mode="lines+markers", name="Income", line={"color": THEME["teal"], "width": 3}))
    line_fig.add_trace(go.Scatter(x=monthly_summary["year_month"], y=monthly_summary["net_savings"], mode="lines+markers", name="Savings", line={"color": THEME["amber"], "width": 2.5}))
    line_fig.update_layout(
        title="Monthly Financial Trend",
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        legend={"orientation": "h", "y": 1.08},
        margin={"l": 10, "r": 10, "t": 60, "b": 10},
    )

    bar_fig = px.bar(
        category_summary,
        x="category",
        y="total_spent",
        color="transactions",
        color_continuous_scale=[[0, "#F4EBD9"], [0.5, "#D46A2E"], [1, "#16324F"]],
        title="Category-Wise Spending",
    )
    bar_fig.update_layout(paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)", margin={"l": 10, "r": 10, "t": 60, "b": 10}, coloraxis_showscale=False)

    pie_fig = px.pie(
        category_summary.head(6),
        names="category",
        values="total_spent",
        hole=0.55,
        color_discrete_sequence=[THEME["teal"], THEME["coral"], THEME["amber"], THEME["leaf"], THEME["ink"], "#C28F52"],
        title="Top Expense Mix",
    )
    pie_fig.update_layout(paper_bgcolor="rgba(255,255,255,0)", margin={"l": 10, "r": 10, "t": 60, "b": 10})

    payment_fig = px.treemap(
        payment_summary,
        path=["payment_method"],
        values="total_amount",
        color="transactions",
        color_continuous_scale=[[0, "#EEE3D0"], [0.5, "#4C956C"], [1, "#16324F"]],
        title="Payment Method Footprint",
    )
    payment_fig.update_layout(paper_bgcolor="rgba(255,255,255,0)", margin={"l": 10, "r": 10, "t": 60, "b": 10}, coloraxis_showscale=False)

    weekday_fig = px.area(
        weekday_summary,
        x="weekday",
        y="total_spent",
        markers=True,
        line_shape="spline",
        color_discrete_sequence=[THEME["leaf"]],
        title="Weekday Spending Pattern",
    )
    weekday_fig.update_layout(paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)", margin={"l": 10, "r": 10, "t": 60, "b": 10})

    budget_fig = go.Figure()
    budget_fig.add_trace(go.Bar(x=latest_budget_view["category"], y=latest_budget_view["budget_limit"], name="Budget", marker_color=THEME["sand"]))
    budget_fig.add_trace(go.Bar(x=latest_budget_view["category"], y=latest_budget_view["actual_spend"], name="Actual", marker_color=THEME["rose"]))
    budget_fig.update_layout(
        title="Latest Month Budget vs Actual",
        barmode="group",
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        margin={"l": 10, "r": 10, "t": 60, "b": 10},
    )

    scatter_fig = px.scatter(
        expense_df,
        x="date",
        y="amount",
        color="category",
        size="amount",
        hover_data=["merchant", "payment_method", "city"],
        title="Transaction Intensity Map",
        color_discrete_sequence=[THEME["teal"], THEME["coral"], THEME["amber"], THEME["leaf"], THEME["ink"], "#AA6A39", "#C8553D", "#588157", "#4D908E", "#6C757D", "#B56576"],
    )
    scatter_fig.update_layout(paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)", margin={"l": 10, "r": 10, "t": 60, "b": 10})

    return {
        "line": line_fig,
        "bar": bar_fig,
        "pie": pie_fig,
        "payment": payment_fig,
        "weekday": weekday_fig,
        "budget": budget_fig,
        "scatter": scatter_fig,
    }


def filtered_dataset(base_df: pd.DataFrame) -> pd.DataFrame:
    source_df = base_df.copy()
    st.sidebar.markdown("### Data Options")
    if st.sidebar.button("Regenerate Demo Dataset", use_container_width=True):
        run_pipeline(source=None, seed=56, months=12, start_date="2025-01-01")
        st.cache_data.clear()
        st.rerun()

    template_bytes = TEMPLATE_DATA_PATH.read_bytes() if TEMPLATE_DATA_PATH.exists() else b""
    st.sidebar.download_button("Download CSV Template", data=template_bytes, file_name="user_input_template.csv", mime="text/csv", use_container_width=True)

    uploaded_file = st.sidebar.file_uploader("Upload your CSV", type=["csv"])
    if uploaded_file is not None:
        uploaded_df = pd.read_csv(uploaded_file)
        source_df = clean_expense_data(uploaded_df)

    st.sidebar.caption("Use the synthetic dataset for demos or upload your own CSV with the same columns.")
    st.sidebar.markdown("### Control Room")

    min_date = source_df["date"].min().date()
    max_date = source_df["date"].max().date()
    date_range = st.sidebar.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    category_options = sorted(source_df["category"].unique().tolist())
    type_options = ["All"] + sorted(source_df["type"].unique().tolist())
    payment_options = sorted(source_df["payment_method"].unique().tolist())

    selected_categories = st.sidebar.multiselect("Categories", category_options, default=category_options)
    selected_type = st.sidebar.selectbox("Transaction type", type_options, index=0)
    selected_payments = st.sidebar.multiselect("Payment methods", payment_options, default=payment_options)

    working_df = source_df.copy()

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_value, end_value = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        working_df = working_df[(working_df["date"] >= start_value) & (working_df["date"] <= end_value)]

    working_df = working_df[working_df["category"].isin(selected_categories)]
    working_df = working_df[working_df["payment_method"].isin(selected_payments)]

    if selected_type != "All":
        working_df = working_df[working_df["type"] == selected_type]

    return working_df


def main() -> None:
    inject_styles()
    base_df = load_project_dataframe()
    base_df["date"] = pd.to_datetime(base_df["date"])
    df = filtered_dataset(base_df)
    if df.empty:
        st.warning("No records match the current filters. Adjust the sidebar selections to continue.")
        return
    tables = build_analysis_tables(df)
    figures = build_figures(df, tables)
    kpis = tables["kpis"]

    st.markdown(
        """
        <div class="hero-panel">
            <div class="hero-kicker">Data Science • Finance Analytics • Portfolio-Ready</div>
            <h1 class="hero-title">Expense Intelligence Studio</h1>
            <p class="hero-copy">
                Track expenses, simulate financial behaviour, monitor budgets, and present analyst-grade insights
                through a polished dashboard built with Python, Pandas, Plotly, and Streamlit.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_columns = st.columns(4)
    metric_columns[0].markdown(build_metric_card("Total Income", currency(kpis["total_income"]), f"Peak month: {kpis['peak_expense_month']}"), unsafe_allow_html=True)
    metric_columns[1].markdown(build_metric_card("Total Expense", currency(kpis["total_expense"]), f"Top category: {kpis['top_category']}"), unsafe_allow_html=True)
    metric_columns[2].markdown(build_metric_card("Net Savings", currency(kpis["net_savings"]), f"Savings rate: {kpis['savings_rate']}%"), unsafe_allow_html=True)
    metric_columns[3].markdown(build_metric_card("Avg Monthly Expense", currency(kpis["average_monthly_expense"]), f"Most used payment: {kpis['top_payment_method']}"), unsafe_allow_html=True)

    tab_dashboard, tab_budget, tab_entry, tab_data = st.tabs(
        ["Dashboard", "Budget & Insights", "Add Transaction", "Data & Downloads"]
    )

    with tab_dashboard:
        row_one_col_one, row_one_col_two = st.columns([1.35, 1])
        row_one_col_one.plotly_chart(figures["line"], use_container_width=True)
        row_one_col_two.plotly_chart(figures["pie"], use_container_width=True)

        row_two_col_one, row_two_col_two = st.columns([1.1, 1])
        row_two_col_one.plotly_chart(figures["bar"], use_container_width=True)
        row_two_col_two.plotly_chart(figures["payment"], use_container_width=True)

        row_three_col_one, row_three_col_two = st.columns([1, 1.1])
        row_three_col_one.plotly_chart(figures["weekday"], use_container_width=True)
        row_three_col_two.plotly_chart(figures["scatter"], use_container_width=True)

    with tab_budget:
        top_col, bottom_col = st.columns([1.15, 1])
        top_col.plotly_chart(figures["budget"], use_container_width=True)

        with bottom_col:
            st.markdown('<div class="section-label">Rule-Based Insights</div>', unsafe_allow_html=True)
            if INSIGHTS_REPORT_PATH.exists():
                report_lines = [line.strip() for line in INSIGHTS_REPORT_PATH.read_text(encoding="utf-8").splitlines() if line.strip() and line[0].isdigit()]
                for line in report_lines[:6]:
                    st.markdown(f'<div class="insight-card">{line}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-label">Budget Alerts Table</div>', unsafe_allow_html=True)
        overspending_view = tables["overspending_summary"]
        if overspending_view.empty:
            st.success("No overspending alerts under the current filter selection.")
        else:
            display_df = overspending_view[["year_month", "category", "actual_spend", "budget_limit", "variance", "trend_alert"]].copy()
            display_df.columns = ["Month", "Category", "Actual Spend", "Budget", "Variance", "Trend Alert"]
            st.dataframe(display_df, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-label">Configured Monthly Budgets</div>', unsafe_allow_html=True)
        budget_df = pd.DataFrame(
            [{"Category": category, "Budget Limit": amount} for category, amount in CATEGORY_BUDGETS.items()]
        )
        st.dataframe(budget_df, use_container_width=True, hide_index=True)

    with tab_entry:
        st.markdown("### Add a manual transaction")
        st.caption("This lets you show recruiters both synthetic simulation and user-entered data in one project.")
        with st.form("manual_transaction_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            transaction_date = col1.date_input("Date", value=date.today())
            category = col2.selectbox("Category", sorted(CATEGORY_BUDGETS.keys()) + ["Salary", "Freelance", "Bonus", "Refund"])
            transaction_type = col3.selectbox("Type", ["Expense", "Income"])

            col4, col5, col6 = st.columns(3)
            amount = col4.number_input("Amount", min_value=1.0, value=500.0, step=50.0)
            payment_method = col5.selectbox("Payment Method", ["UPI", "Credit Card", "Debit Card", "Cash", "Net Banking"])
            city = col6.text_input("City", value="Bengaluru")

            description = st.text_input("Description", value="Manual transaction entry")
            merchant = st.text_input("Merchant", value="Local Entry")

            submitted = st.form_submit_button("Save Transaction", use_container_width=True)

            if submitted:
                record = {
                    "transaction_id": f"MANUAL-{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}",
                    "date": str(transaction_date),
                    "category": category,
                    "description": description,
                    "amount": amount,
                    "payment_method": payment_method,
                    "merchant": merchant,
                    "city": city,
                    "type": transaction_type,
                }
                append_manual_transaction(record)
                run_pipeline(source=RAW_DATA_PATH if RAW_DATA_PATH.exists() else None, seed=42, months=12, start_date="2025-01-01")
                st.cache_data.clear()
                st.success("Transaction saved. The dashboard will refresh with your new data.")

        if MANUAL_DATA_PATH.exists():
            st.markdown("### Manual entries")
            st.dataframe(pd.read_csv(MANUAL_DATA_PATH), use_container_width=True, hide_index=True)

    with tab_data:
        st.markdown("### Filtered dataset preview")
        st.dataframe(df, use_container_width=True, hide_index=True)

        download_col_one, download_col_two = st.columns(2)
        download_col_one.download_button(
            "Download filtered dataset",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_expense_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
        if INSIGHTS_REPORT_PATH.exists():
            download_col_two.download_button(
                "Download insights report",
                data=INSIGHTS_REPORT_PATH.read_text(encoding="utf-8"),
                file_name="insights_report.txt",
                mime="text/plain",
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
