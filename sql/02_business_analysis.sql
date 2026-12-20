-- =====================================================================
-- AnalystLab Africa | Week 2 | Track 1 | Maven Fuzzy Factory
-- 02_business_analysis.sql  - answers to Task 2, questions 1-10
-- Portable ANSI SQL: runs on MySQL 8, PostgreSQL and SQL Server (use TOP/FORMAT where noted).
-- Revenue = SUM(price_usd) = gross product sales (before refunds). Net revenue is shown where relevant.
-- =====================================================================

-- Q1. Total number of unique orders
SELECT COUNT(DISTINCT order_id) AS total_unique_orders
FROM orders_mav;

-- Q2. Total revenue generated (gross, net of refunds, and gross profit)
SELECT ROUND(SUM(price_usd), 2)                      AS total_revenue_gross,
       ROUND(SUM(price_usd) - SUM(refund_amount_usd), 2) AS total_revenue_net_of_refunds,
       ROUND(SUM(price_usd - cogs_usd), 2)            AS gross_profit_before_refunds
FROM orders_mav;

-- Q3. Top five products by revenue (the company only sells 4 products, so all four are ranked)
SELECT product_name,
       COUNT(*)                          AS units_sold,
       ROUND(SUM(price_usd), 2)          AS revenue,
       ROUND(SUM(price_usd) * 100.0 / (SELECT SUM(price_usd) FROM order_items), 2) AS pct_of_revenue
FROM order_items
GROUP BY product_name
ORDER BY revenue DESC
LIMIT 5;

-- Q4. Product categories / types
-- The data has no category column. Two product "types" can be derived:
-- (a) the individual product, (b) primary item vs cross-sell (add-on) item.
SELECT item_type,
       COUNT(*)                          AS items_sold,
       ROUND(SUM(price_usd), 2)          AS revenue,
       ROUND(SUM(price_usd - cogs_usd), 2) AS gross_profit
FROM order_items
GROUP BY item_type
ORDER BY revenue DESC;

SELECT product_name, item_type,
       COUNT(*)                          AS items_sold,
       ROUND(SUM(price_usd), 2)          AS revenue,
       ROUND(SUM(price_usd - cogs_usd) * 100.0 / SUM(price_usd), 1) AS margin_pct
FROM order_items
GROUP BY product_name, item_type
ORDER BY revenue DESC;

-- Q5. Marketing sources ranked by website sessions
-- traffic_source = utm_source; sessions with no utm are split into organic_search (search-engine referer) and direct.
SELECT traffic_source,
       COUNT(*)                                             AS sessions,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM website_sessions), 2) AS pct_of_sessions
FROM website_sessions
GROUP BY traffic_source
ORDER BY sessions DESC;

-- Q5b. Same, by source + campaign
SELECT traffic_source, utm_campaign, COUNT(*) AS sessions
FROM website_sessions
GROUP BY traffic_source, utm_campaign
ORDER BY sessions DESC;

-- Q6. Device type with the most traffic
SELECT device_type,
       COUNT(*)                                             AS sessions,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM website_sessions), 2) AS pct_of_sessions
FROM website_sessions
GROUP BY device_type
ORDER BY sessions DESC;

-- Q7. Session-to-order conversion rate (orders per session, one order max per session)
SELECT COUNT(DISTINCT s.website_session_id)                                  AS sessions,
       COUNT(DISTINCT o.order_id)                                            AS orders,
       ROUND(COUNT(DISTINCT o.order_id) * 100.0 / COUNT(DISTINCT s.website_session_id), 2) AS conversion_rate_pct
FROM website_sessions s
LEFT JOIN orders_mav o ON o.website_session_id = s.website_session_id;

-- Q8. Total number and value of refunds
SELECT COUNT(*)                          AS refunded_items,
       COUNT(DISTINCT order_id)          AS orders_with_refunds,
       ROUND(SUM(refund_amount_usd), 2)  AS total_refund_value,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM order_items), 2)          AS refund_rate_pct_of_items,
       ROUND(SUM(refund_amount_usd) * 100.0 / (SELECT SUM(price_usd) FROM orders_mav), 2) AS refund_value_pct_of_revenue
FROM order_item_refunds;

-- Q9. Highest and lowest revenue months
-- MySQL/PostgreSQL: EXTRACT(YEAR FROM ...) works on both. SQL Server: YEAR(created_at), MONTH(created_at).
-- Note: 2012-03 (starts 19 Mar) and 2015-03 (ends 19 Mar) are PARTIAL months; the second query excludes them.
WITH monthly AS (
    SELECT EXTRACT(YEAR FROM created_at)  AS yr,
           EXTRACT(MONTH FROM created_at) AS mth,
           COUNT(*)                       AS orders,
           ROUND(SUM(price_usd), 2)       AS revenue
    FROM orders_mav
    GROUP BY EXTRACT(YEAR FROM created_at), EXTRACT(MONTH FROM created_at)
)
SELECT 'HIGHEST' AS rank_type, yr, mth, orders, revenue FROM (SELECT * FROM monthly ORDER BY revenue DESC LIMIT 1) h
UNION ALL
SELECT 'LOWEST (incl. partial months)', yr, mth, orders, revenue FROM (SELECT * FROM monthly ORDER BY revenue ASC LIMIT 1) l
UNION ALL
SELECT 'LOWEST (full months only)', yr, mth, orders, revenue
FROM (SELECT * FROM monthly WHERE NOT (yr = 2012 AND mth = 3) AND NOT (yr = 2015 AND mth = 3) ORDER BY revenue ASC LIMIT 1) f;

-- Q9b. Full monthly revenue trend (feeds the Power BI chart)
SELECT EXTRACT(YEAR FROM created_at) AS yr, EXTRACT(MONTH FROM created_at) AS mth,
       COUNT(*) AS orders, ROUND(SUM(price_usd), 2) AS revenue
FROM orders_mav
GROUP BY EXTRACT(YEAR FROM created_at), EXTRACT(MONTH FROM created_at)
ORDER BY yr, mth;

-- Q10. Average order value
SELECT ROUND(AVG(price_usd), 2)               AS avg_order_value,
       ROUND(SUM(price_usd) / COUNT(*), 2)    AS aov_check,
       ROUND(AVG(items_purchased), 2)         AS avg_items_per_order
FROM orders_mav;
