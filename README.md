# Sales & Customer Performance Analysis (Retail)

End-to-end data analytics project: Python, SQL and Power BI/Tableau plan.

## Overview
A retail business sells Furniture, Technology and Office Supplies in 4 US regions. Sales grew 22 to 28% a year, but profit margin stayed near 13%. This project finds where profit leaks, who the valuable customers are, and what sales to expect next.

> Dataset is synthetic (5,200 orders, 800 customers, 2023 to 2025) with the same columns as Kaggle's Superstore. The scripts also work with the real file after renaming columns.

## Tools
Python (pandas, numpy, matplotlib, seaborn), SQL (SQLite syntax, portable), Power BI/Tableau (DAX measures provided), Git/GitHub.

## Methodology
1. Business problem, 5 questions, 7 KPIs
2. Data cleaning: duplicates, missing values, types, dates, outliers (IQR)
3. Feature engineering: Year, Month, Quarter, Profit Margin %, Shipping Days, RFM
4. EDA: 13 charts
5. Advanced: RFM segments, cohort retention, 3-month forecast
6. SQL: 8 queries (joins, CTEs, window functions)
7. Dashboard plan with DAX
8. Insights and recommendations

## Key findings
- Sales $3.16M, profit $418K, margin 13.3%
- 30%+ discounts lost about $56K; no-discount orders earn 22.5% margin
- South region margin 11.1% vs Central 14.4%
- 183 Champions = 50.4% of revenue; 100 At Risk customers hold $392K
- Nov + Dec = 30.7% of sales
- Forecast Jan to Mar 2026: about $114K, $123K, $137K (MAPE 16.4%)

See `INSIGHTS_AND_RECOMMENDATIONS.md` for the 5 recommendations.

## Folder structure
```
superstore_project/
├── README.md
├── INSIGHTS_AND_RECOMMENDATIONS.md
├── INTERVIEW_PREP.md
├── run_all.py
├── Superstore_Analysis.ipynb
├── data/        raw, clean, features, RFM, cohort, forecast, SQLite db
├── scripts/     01_generate_data ... 05_run_sql
├── charts/      16 PNG charts
├── sql/         queries.sql
└── dashboard/   DASHBOARD_PLAN_AND_DAX.md
```

## How to run
```bash
pip install pandas numpy matplotlib seaborn
python run_all.py
```
