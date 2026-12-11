# Interview Prep

## Resume bullets
- Analysed 5,200 retail orders (3 years, $3.16M sales) using Python, SQL and Power BI to find where profit was leaking.
- Identified that discounts of 30%+ caused about $56K in losses (margin -3.9% to -15.9% vs 22.5% with no discount) and recommended a 20% discount cap.
- Segmented 800 customers with RFM: 183 Champions generate 50.4% of revenue; flagged 100 At Risk customers holding $392K for a win-back campaign.
- Cleaned data (35 duplicates, 100+ missing values, 5 outliers) and built 16 charts, cohort retention analysis and a 3-month sales forecast (back-test MAPE 16.4%).
- Wrote 8 SQL queries (CTEs, window functions, joins) and designed a 3-page dashboard with 15+ DAX measures.

## 10 likely questions with short model answers
1. **Walk me through the project.** I took retail sales data, cleaned it, engineered features, explored it with 16 charts, segmented customers with RFM, forecast 3 months, and gave 5 recommendations. The main finding is that heavy discounts destroy profit.
2. **How did you handle missing values?** Region was filled from State because each state maps to one region. Missing Sales was rebuilt from the product's median unit price x quantity x (1 - discount). I did not just drop rows, because that loses data.
3. **How did you handle outliers?** IQR rule per sub-category with a 3x multiplier, then capped the value and scaled profit so the margin stayed consistent.
4. **What is RFM?** Recency (days since last order), Frequency (number of orders), Monetary (total spend). Each is scored 1 to 5 using quantiles, then combined into labels like Champions and At Risk.
5. **Why did you rank before qcut?** Many customers share the same frequency, so qcut fails on duplicate bin edges. Ranking with method="first" breaks ties.
6. **How does your forecast work and how good is it?** Linear trend multiplied by a monthly seasonal index. Back-tested on the last 6 months, MAPE was 16.4%. Simple, explainable, but it cannot capture sudden events. I would try Prophet or SARIMA next.
7. **What is the biggest business insight?** Discounts of 30% and above cause losses. Correlation between discount and margin is -0.85.
8. **Correlation vs causation here?** The correlation is strong, but discounts may also be given on already low-margin items. I would run an A/B test or compare the same product at different discounts before claiming causation.
9. **Explain a window function you used.** LAG() for year-over-year growth: it reads the previous year's row so I can compute (this year - last year) / last year without a self-join. RANK() with PARTITION BY gave top 3 products per category.
10. **What would you do differently with more time or real data?** Use real order-level cost data, add product returns, test Prophet, run a discount elasticity model, and automate refresh in Power BI. Also be clear that this dataset is synthetic.
