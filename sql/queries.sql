-- Table: sales (loaded from superstore_features.csv). Works in SQLite, PostgreSQL, MySQL 8+.
-- Columns used: order_id, order_date, customer_id, segment, region, state, category, sub_category,
--               product_name, sales, quantity, discount, profit, year, month, customer_segment

-- Q1. KPI summary: total sales, profit, margin, orders, average order value
SELECT ROUND(SUM(sales),0) AS total_sales, ROUND(SUM(profit),0) AS total_profit,
       ROUND(SUM(profit)*100.0/SUM(sales),1) AS margin_pct,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales)/COUNT(DISTINCT order_id),0) AS avg_order_value
FROM sales;

-- Q2. Region and category performance (GROUP BY, multiple dimensions), worst margin first
SELECT region, category, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(SUM(profit)*100.0/SUM(sales),1) AS margin_pct
FROM sales GROUP BY region, category ORDER BY margin_pct ASC;

-- Q3. Discount band impact on profit (CASE WHEN)
SELECT CASE WHEN discount = 0 THEN '0% (none)' WHEN discount <= 0.2 THEN '10-20%'
            WHEN discount <= 0.3 THEN '30%' ELSE '40-50%' END AS discount_band,
       COUNT(*) AS order_lines, ROUND(SUM(profit),0) AS profit,
       ROUND(SUM(profit)*100.0/SUM(sales),1) AS margin_pct
FROM sales GROUP BY discount_band ORDER BY margin_pct DESC;

-- Q4. Year-over-year sales growth (CTE + LAG window function)
WITH yearly AS (SELECT year, SUM(sales) AS sales FROM sales GROUP BY year)
SELECT year, ROUND(sales,0) AS sales,
       ROUND((sales - LAG(sales) OVER (ORDER BY year)) * 100.0 / LAG(sales) OVER (ORDER BY year),1) AS yoy_growth_pct
FROM yearly;

-- Q5. Top 3 products by profit inside each category (RANK window function)
SELECT * FROM (
  SELECT category, product_name, ROUND(SUM(profit),0) AS profit,
         RANK() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rnk
  FROM sales GROUP BY category, product_name)
WHERE rnk <= 3 ORDER BY category, rnk;

-- Q6. Running (cumulative) sales by month (window SUM)
WITH monthly AS (SELECT yearmonth, SUM(sales) AS sales FROM sales GROUP BY yearmonth)
SELECT yearmonth, ROUND(sales,0) AS monthly_sales,
       ROUND(SUM(sales) OVER (ORDER BY yearmonth),0) AS cumulative_sales
FROM monthly ORDER BY yearmonth;

-- Q7. Top 10 customers and their share of total sales (CTE + subquery)
WITH cust AS (SELECT customer_id, segment, SUM(sales) AS sales, COUNT(DISTINCT order_id) AS orders
              FROM sales GROUP BY customer_id, segment)
SELECT customer_id, segment, orders, ROUND(sales,0) AS sales,
       ROUND(sales*100.0/(SELECT SUM(sales) FROM sales),2) AS pct_of_total
FROM cust ORDER BY sales DESC LIMIT 10;

-- Q8. Loss-making sub-categories: share of loss orders + money lost (JOIN of two aggregates)
SELECT a.sub_category, a.total_profit, b.loss_lines, b.loss_amount,
       ROUND(b.loss_lines*100.0/a.lines,1) AS loss_line_pct
FROM (SELECT sub_category, COUNT(*) AS lines, ROUND(SUM(profit),0) AS total_profit
      FROM sales GROUP BY sub_category) a
JOIN (SELECT sub_category, COUNT(*) AS loss_lines, ROUND(SUM(profit),0) AS loss_amount
      FROM sales WHERE profit < 0 GROUP BY sub_category) b
  ON a.sub_category = b.sub_category
ORDER BY b.loss_amount ASC;
