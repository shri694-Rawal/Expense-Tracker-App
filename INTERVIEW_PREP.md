# Interview Preparation

## 10 Interview Questions with Answers

### 1. What problem does this project solve?

It solves the problem of turning raw transaction records into meaningful expense insights. Instead of manually reviewing logs, the app categorizes, summarizes, visualizes, and flags overspending patterns for better financial decisions.

### 2. Why did you use synthetic data?

Real financial data is private and difficult to access. Synthetic data allowed me to simulate realistic spending behaviour while still demonstrating data cleaning, analysis, feature engineering, and dashboard design.

### 3. What columns are used in the dataset?

The project uses transaction ID, date, category, description, amount, payment method, merchant, city, and type. These fields support both operational tracking and business analysis.

### 4. What preprocessing did you perform?

I removed duplicates, handled missing records, standardized text fields, converted dates and amounts, and created engineered columns such as month, weekday, year-month, weekend flag, signed amount, and budget limits.

### 5. How do you detect overspending?

I compare actual monthly spend against predefined category budgets and also check whether the current month is significantly above the recent rolling average for that category.

### 6. What analysis does the project provide?

It provides category-wise spending, monthly income vs expense vs savings, payment method usage, weekday patterns, budget comparisons, and rule-based insight generation.

### 7. Why did you choose Streamlit?

Streamlit is a fast way to convert Python-based analysis into a recruiter-friendly interactive dashboard. It is easy to deploy and shows that I can move from notebooks to usable applications.

### 8. How is this relevant to analyst roles?

The project demonstrates core analyst skills: data cleaning, KPI creation, visualization, business storytelling, and turning metrics into decisions. These are directly relevant for Data Analyst, Business Analyst, and Financial Analyst positions.

### 9. What would you improve next?

I would add real-time ingestion, machine learning-based spend prediction, anomaly detection, cloud deployment, and a database-backed multi-user system.

### 10. How would you explain the project to HR in simple terms?

I built a finance analytics app that simulates expense tracking and helps users understand where money is going through charts, budgets, and insights. It shows both my coding and business analysis skills.

## HR-Friendly Explanation

This project shows that I can take a business problem, create a usable dataset, analyze it, and present the results in a clean application. It is not only about coding; it is about solving a real decision-making problem with data.

## Technical Explanation

The solution uses modular Python scripts for synthetic data generation, preprocessing, aggregation, visualization, and insight generation. The final layer is an interactive Streamlit dashboard with filters, KPIs, and budget monitoring views. The architecture is designed so the same workflow can later be upgraded to real data or API integrations.
