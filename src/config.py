from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
IMAGE_DIR = BASE_DIR / "images"

RAW_DATA_PATH = DATA_DIR / "synthetic_expenses.csv"
CLEAN_DATA_PATH = DATA_DIR / "cleaned_expenses.csv"
MANUAL_DATA_PATH = DATA_DIR / "manual_expenses.csv"
TEMPLATE_DATA_PATH = DATA_DIR / "user_input_template.csv"

MONTHLY_SUMMARY_PATH = OUTPUT_DIR / "monthly_summary.csv"
CATEGORY_SUMMARY_PATH = OUTPUT_DIR / "category_summary.csv"
PAYMENT_SUMMARY_PATH = OUTPUT_DIR / "payment_summary.csv"
OVESPENDING_SUMMARY_PATH = OUTPUT_DIR / "overspending_summary.csv"
INSIGHTS_REPORT_PATH = OUTPUT_DIR / "insights_report.txt"
KPI_SUMMARY_PATH = OUTPUT_DIR / "kpi_summary.csv"

CHART_PATHS = {
    "category_spend": IMAGE_DIR / "category_spend.png",
    "expense_mix": IMAGE_DIR / "expense_mix.png",
    "monthly_trend": IMAGE_DIR / "monthly_trend.png",
    "payment_mix": IMAGE_DIR / "payment_mix.png",
    "weekday_pattern": IMAGE_DIR / "weekday_pattern.png",
    "budget_vs_actual": IMAGE_DIR / "budget_vs_actual.png",
}

EXPENSE_CATEGORIES = [
    "Rent",
    "Groceries",
    "Food",
    "Transport",
    "Utilities",
    "Entertainment",
    "Shopping",
    "Healthcare",
    "Education",
    "Travel",
    "Subscriptions",
]

INCOME_CATEGORIES = [
    "Salary",
    "Freelance",
    "Bonus",
    "Refund",
]

PAYMENT_METHODS = [
    "UPI",
    "Credit Card",
    "Debit Card",
    "Cash",
    "Net Banking",
]

CITIES = [
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Pune",
    "Chennai",
]

CATEGORY_BUDGETS = {
    "Rent": 22000,
    "Groceries": 6500,
    "Food": 4500,
    "Transport": 3500,
    "Utilities": 3000,
    "Entertainment": 3000,
    "Shopping": 4000,
    "Healthcare": 2500,
    "Education": 2800,
    "Travel": 5000,
    "Subscriptions": 1200,
}

CHART_COLORS = {
    "ink": "#16324F",
    "teal": "#1B6B6F",
    "amber": "#D97706",
    "sand": "#F4EBD9",
    "coral": "#D46A2E",
    "slate": "#31475E",
    "leaf": "#4C956C",
    "rose": "#C8553D",
}

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

MERCHANTS = {
    "Rent": ["Landlord Transfer", "Property Owner"],
    "Groceries": ["BigBasket", "DMart", "Reliance Fresh", "Local Market"],
    "Food": ["Swiggy", "Zomato", "Cafe", "Quick Bites"],
    "Transport": ["Uber", "Ola", "Metro Card", "Fuel Station"],
    "Utilities": ["Electricity Board", "Broadband", "Water Bill"],
    "Entertainment": ["BookMyShow", "Gaming Store", "Weekend Plan"],
    "Shopping": ["Amazon", "Flipkart", "Lifestyle", "Local Store"],
    "Healthcare": ["Apollo Pharmacy", "Clinic", "Lab Test"],
    "Education": ["Udemy", "Coursera", "Bookstore", "Exam Fee"],
    "Travel": ["Airline", "Train Ticket", "Hotel", "Trip Booking"],
    "Subscriptions": ["Spotify", "Netflix", "YouTube Premium", "Cloud Tool"],
    "Salary": ["Primary Employer"],
    "Freelance": ["Client Payment"],
    "Bonus": ["Performance Bonus"],
    "Refund": ["Refund Credit"],
}

DESCRIPTION_TEMPLATES = {
    "Rent": "Monthly rent transfer",
    "Groceries": "Household grocery purchase",
    "Food": "Dining or food delivery",
    "Transport": "Daily travel expense",
    "Utilities": "Monthly utility payment",
    "Entertainment": "Weekend entertainment spend",
    "Shopping": "Lifestyle or personal shopping",
    "Healthcare": "Health and wellness expense",
    "Education": "Learning and skill-building expense",
    "Travel": "Planned travel expense",
    "Subscriptions": "Recurring digital subscription",
    "Salary": "Monthly salary credit",
    "Freelance": "Freelance payment received",
    "Bonus": "Quarterly or festive bonus",
    "Refund": "Refund from prior purchase",
}

