# Final Insights and Recommendations

> Data note: this project uses a synthetic dataset (5,200 orders, 800 customers, Jan 2023 to Dec 2025), so numbers are for learning and portfolio use. The method works unchanged on the real Kaggle Superstore CSV.

## Headline numbers
| KPI | Value |
|---|---|
| Total Sales | $3.16M |
| Total Profit | $418K |
| Profit Margin | 13.3% |
| Orders | 5,200 |
| Average Order Value | $607 |
| Average Discount | 14.1% |
| Orders making a loss | 26.9% |

## Key findings
1. **Sales grow, margin is flat.** Sales grew 28.3% in 2024 and 22.4% in 2025, but margin stayed around 13 to 14%. Growth is not turning into proportionally better profit.
2. **Discounts are the biggest profit leak.** Orders with no discount earn a 22.5% margin. At 30% discount margin is -3.9%, and at 40 to 50% it is -15.9%. Discounts of 30% and above produced about $56K of losses on 1,324 order lines. Correlation of discount with margin is -0.85.
3. **No sub-category is loss-making overall, but some are close.** Binders earn only $1.9K profit on a 40.4% loss-order rate, and Tables have a 37.5% loss-order rate. Copiers and Machines carry the highest absolute profit ($105K and $97K).
4. **South is the weakest region.** Margin is 11.1% versus 14.4% in Central. South Furniture is the lowest region-category pair at 8.8%.
5. **Technology drives profit.** Technology has 15.5% margin versus 10.3% for Furniture, and Office Copier B is the single most profitable product ($64K).
6. **Strong seasonality.** November and December bring 30.7% of all sales.
7. **Customers are concentrated.** 183 Champions give 50.4% of revenue. 100 At Risk customers hold 12.4% of revenue ($392K) and have not ordered for about 8 months on average.
8. **Forecast.** Expected sales for Jan to Mar 2026 are about $114K, $123K and $137K. Back-test error (MAPE) is 16.4%, so treat it as a planning range, not an exact figure.

## 5 actionable recommendations
1. **Cap discounts at 20%.** Require manager approval above 20%. Based on this data, stopping 30%+ discounts would remove about $56K of losses (at some volume risk).
2. **Re-price or bundle Tables and Binders.** They have the highest loss-order rates. Raise prices, set minimum order values, or sell Binders as part of Paper/Storage bundles.
3. **Fix the South region.** Review supplier cost, freight and discount practice in South Furniture, where margin is 8.8%.
4. **Launch a win-back campaign for the 100 At Risk customers.** A small targeted offer (not a deep discount) to recover part of $392K revenue at risk.
5. **Plan inventory and staffing for Nov to Dec.** Build stock in October. Use the peak to sell full-price Technology items instead of discounting.

## Limitations
Synthetic data; one line per order; forecast uses simple trend + seasonality with only 36 months; cohort retention for recent cohorts is based on fewer observed periods.
