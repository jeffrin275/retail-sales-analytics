# Dashboard Plan (Power BI / Tableau)

**Data source:** `data/superstore_features.csv` (Get Data > Text/CSV). Set Order Date / Ship Date as Date type.
Create a Date table (Modeling > New Table) and mark it as the date table.

## Page 1: Executive Overview
| Area | Visual | Fields |
|---|---|---|
| Top row | 5 KPI cards | Total Sales, Total Profit, Profit Margin %, Orders, Avg Discount |
| Left | Line chart | YearMonth vs Sales and Profit |
| Middle | Clustered bar | Region vs Sales, Profit |
| Right | Bar chart | Sub-Category vs Profit (red when negative) |
| Slicers | Year, Region, Category, Segment | |

## Page 2: Profit Leakage
- Column chart: Discount % vs Profit Margin % (shows loss from 30% discount upwards)
- Matrix heatmap: Region x Category, value = Profit Margin %, conditional formatting red-to-blue
- Table: Bottom 10 products by profit (Top N filter)
- KPI card: Loss-Making Order Rate

## Page 3: Customers
- Bar chart: Customer Segment (RFM) vs Revenue
- Card: Champions revenue share, At Risk customer count
- Table: At Risk customers with Recency, Frequency, Monetary (call-list for sales team)
- Slicer: Customer Segment

## Colour rules
Blue = normal, orange = highlight, red = loss only. Titles should state the insight.

# DAX Measures

```DAX
Total Sales = SUM(Sales[Sales])
Total Profit = SUM(Sales[Profit])
Profit Margin % = DIVIDE([Total Profit], [Total Sales], 0)
Orders = DISTINCTCOUNT(Sales[Order ID])
Average Order Value = DIVIDE([Total Sales], [Orders], 0)
Avg Discount = AVERAGE(Sales[Discount])
Avg Shipping Days = AVERAGE(Sales[Shipping Days])

Loss Making Orders = CALCULATE(COUNTROWS(Sales), Sales[Profit] < 0)
Loss Order Rate = DIVIDE([Loss Making Orders], COUNTROWS(Sales), 0)

Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR('Date'[Date]))
Sales YoY % = DIVIDE([Total Sales] - [Sales LY], [Sales LY], 0)
Sales YTD = TOTALYTD([Total Sales], 'Date'[Date])

High Discount Loss = CALCULATE([Total Profit], Sales[Discount] >= 0.3)

Champions Revenue Share =
DIVIDE(
    CALCULATE([Total Sales], Sales[Customer Segment] = "Champions"),
    CALCULATE([Total Sales], ALL(Sales[Customer Segment])), 0)

At Risk Customers =
CALCULATE(DISTINCTCOUNT(Sales[Customer ID]), Sales[Customer Segment] = "At Risk")

Repeat Customer Rate =
VAR Repeat = COUNTROWS(FILTER(VALUES(Sales[Customer ID]), CALCULATE(DISTINCTCOUNT(Sales[Order ID])) >= 2))
RETURN DIVIDE(Repeat, DISTINCTCOUNT(Sales[Customer ID]), 0)
```
