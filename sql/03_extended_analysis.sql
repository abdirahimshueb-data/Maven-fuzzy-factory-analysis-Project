-- =====================================================================
-- 03_extended_analysis.sql - supporting queries for Power BI pages and Task 4 insights
-- =====================================================================

-- E1. Conversion rate by traffic source and campaign
SELECT s.traffic_source, s.utm_campaign,
       COUNT(*) AS sessions, SUM(s.is_converted) AS orders,
       ROUND(SUM(s.is_converted) * 100.0 / COUNT(*), 2) AS conversion_rate_pct
FROM website_sessions s
GROUP BY s.traffic_source, s.utm_campaign
ORDER BY sessions DESC;

-- E2. Conversion rate by device
SELECT device_type, COUNT(*) AS sessions, SUM(is_converted) AS orders,
       ROUND(SUM(is_converted) * 100.0 / COUNT(*), 2) AS conversion_rate_pct
FROM website_sessions GROUP BY device_type;

-- E3. New vs repeat sessions
SELECT session_type, COUNT(*) AS sessions, SUM(is_converted) AS orders,
       ROUND(SUM(is_converted) * 100.0 / COUNT(*), 2) AS conversion_rate_pct
FROM website_sessions GROUP BY session_type;

-- E4. Refund analysis by product
SELECT oi.product_name,
       COUNT(*)                          AS items_sold,
       SUM(oi.is_refunded)               AS items_refunded,
       ROUND(SUM(oi.is_refunded) * 100.0 / COUNT(*), 2) AS refund_rate_pct,
       ROUND(SUM(oi.refund_amount_usd), 2) AS refund_value
FROM order_items oi
GROUP BY oi.product_name
ORDER BY refund_rate_pct DESC;

-- E5. Refunds by year-month
SELECT EXTRACT(YEAR FROM created_at) AS yr, EXTRACT(MONTH FROM created_at) AS mth,
       COUNT(*) AS refunds, ROUND(SUM(refund_amount_usd), 2) AS refund_value
FROM order_item_refunds
GROUP BY EXTRACT(YEAR FROM created_at), EXTRACT(MONTH FROM created_at)
ORDER BY yr, mth;

-- E6. Revenue and orders by year
SELECT EXTRACT(YEAR FROM created_at) AS yr, COUNT(*) AS orders, ROUND(SUM(price_usd),2) AS revenue,
       ROUND(AVG(price_usd),2) AS aov
FROM orders_mav GROUP BY EXTRACT(YEAR FROM created_at) ORDER BY yr;

-- E7. Orders with a cross-sell item vs single-item orders
SELECT CASE WHEN items_purchased > 1 THEN 'Multi-item order' ELSE 'Single-item order' END AS order_type,
       COUNT(*) AS orders, ROUND(AVG(price_usd),2) AS aov,
       ROUND(AVG(refund_amount_usd),2) AS avg_refund
FROM orders_mav GROUP BY CASE WHEN items_purchased > 1 THEN 'Multi-item order' ELSE 'Single-item order' END;

-- E8. Revenue by traffic source (join sessions -> orders)
SELECT s.traffic_source, COUNT(o.order_id) AS orders, ROUND(SUM(o.price_usd),2) AS revenue,
       ROUND(SUM(o.price_usd) / COUNT(DISTINCT s.website_session_id), 3) AS revenue_per_session
FROM website_sessions s
LEFT JOIN orders_mav o ON o.website_session_id = s.website_session_id
GROUP BY s.traffic_source ORDER BY revenue DESC;

-- E9. Gross margin by product
SELECT product_name, ROUND(SUM(price_usd),2) AS revenue, ROUND(SUM(price_usd - cogs_usd),2) AS gross_profit,
       ROUND(SUM(price_usd - cogs_usd) * 100.0 / SUM(price_usd), 1) AS margin_pct
FROM order_items GROUP BY product_name ORDER BY gross_profit DESC;

-- E10. Page-view funnel (pageview file is truncated at 16 Jan 2015: restrict sessions to the covered window)
WITH covered AS (SELECT website_session_id FROM website_sessions WHERE website_session_id <= 421956),
pages AS (
  SELECT DISTINCT p.website_session_id, p.pageview_url FROM website_pageviews p
)
SELECT
  COUNT(DISTINCT c.website_session_id) AS sessions,
  COUNT(DISTINCT CASE WHEN pg.pageview_url = '/products' THEN c.website_session_id END) AS saw_products,
  COUNT(DISTINCT CASE WHEN pg.pageview_url IN ('/the-original-mr-fuzzy','/the-forever-love-bear','/the-birthday-sugar-panda','/the-hudson-river-mini-bear') THEN c.website_session_id END) AS saw_product_page,
  COUNT(DISTINCT CASE WHEN pg.pageview_url = '/cart' THEN c.website_session_id END) AS saw_cart,
  COUNT(DISTINCT CASE WHEN pg.pageview_url = '/shipping' THEN c.website_session_id END) AS saw_shipping,
  COUNT(DISTINCT CASE WHEN pg.pageview_url IN ('/billing','/billing-2') THEN c.website_session_id END) AS saw_billing,
  COUNT(DISTINCT CASE WHEN pg.pageview_url = '/thank-you-for-your-order' THEN c.website_session_id END) AS ordered
FROM covered c
JOIN pages pg ON pg.website_session_id = c.website_session_id;
