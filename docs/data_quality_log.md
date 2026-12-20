# Data quality log

## 1. Structure and profiling (raw files)

| Table | Rows | Columns | Null cells | Duplicate rows | Duplicate primary keys | First record | Last record |
|---|---|---|---|---|---|---|---|
| website_sessions | 472,871 | 9 | 289,901 | 0 | 0 | 2012-03-19 08:04:00 | 2015-03-19 07:59:00 |
| website_pageviews | 1,048,575 | 4 | 0 | 0 | 0 | 2012-03-19 08:04:00 | 2015-01-16 19:03:00 |
| orders_mav | 32,313 | 8 | 0 | 0 | 0 | 2012-03-19 10:42:00 | 2015-03-19 05:38:00 |
| order_items | 40,025 | 7 | 0 | 0 | 0 | 2012-03-19 10:42:00 | 2015-03-19 05:38:00 |
| order_item_refunds | 1,731 | 5 | 0 | 0 | 0 | 2012-04-06 11:32:00 | 2015-04-01 18:11:00 |
| products | 4 | 3 | 0 | 0 | 0 | 2012-03-19 08:00:00 | 2014-02-05 10:00:00 |

## 2. Null values

- `website_sessions.utm_source / utm_campaign / utm_content`: 83,328 nulls (17.6% of sessions). These are NOT errors: they are sessions that did not come from a tagged paid campaign. Rule applied: null utm_source with a search-engine http_referer = `organic_search` (43,411 sessions); null utm_source and null http_referer = `direct` (39,917 sessions).
- `website_sessions.http_referer`: 39,917 nulls = direct / type-in visits (same sessions as the `direct` group above).
- All other columns in all other tables: no nulls.

## 3. Duplicates
- No fully duplicated rows and no duplicate primary keys in any table.

## 4. Data types / inconsistencies fixed
- `created_at` was text in `m/d/yyyy h:mm` format in every table -> converted to a proper datetime (ISO 8601).
- Raw CSV headers carry a hidden UTF-8 BOM, which breaks the first column name in SQL/Power BI -> removed.
- Text columns trimmed of stray whitespace; ID columns are integers; money columns are decimals (2 dp).

## 5. Referential integrity checks (0 = clean)

- orders.website_session_id not in website_sessions: **0**
- order_items.order_id not in orders: **0**
- order_items.product_id not in products: **0**
- orders.primary_product_id not in products: **0**
- order_item_refunds.order_item_id not in order_items: **0**
- order_item_refunds.order_id not in orders: **0**
- website_pageviews.website_session_id not in website_sessions: **0**
- orders.price_usd total != sum(order_items.price_usd) per order: **0**

## 6. IMPORTANT finding: website_pageviews.csv is truncated
- The file has exactly 1,048,575 data rows (+1 header = 1,048,576 = Excel's maximum row count). It stops at 2015-01-16 19:03:00 and its highest session id is 421,956, whereas website_sessions runs to 2015-03-19 07:59:00 (session id 472,871).
- So pageview data covers only 421,956 of 472,871 sessions (89.2%). The file was most likely saved/exported through Excel.
- Treatment: all headline KPIs (orders, revenue, sessions, conversion, refunds) use the complete tables and are unaffected. Pageview/funnel analysis is restricted to sessions up to 16 Jan 2015 and is labelled as such.

## 7. Keys and relationships
| Table | Primary key | Foreign keys |
|---|---|---|
| products | product_id | - |
| website_sessions | website_session_id | user_id (user, no user table supplied) |
| website_pageviews | website_pageview_id | website_session_id -> website_sessions |
| orders_mav | order_id | website_session_id -> website_sessions; primary_product_id -> products |
| order_items | order_item_id | order_id -> orders_mav; product_id -> products |
| order_item_refunds | order_item_refund_id | order_item_id -> order_items; order_id -> orders_mav |

Relationships: website_sessions 1-to-many website_pageviews; website_sessions 1-to-0/1 orders_mav (one order per converting session); orders_mav 1-to-many order_items; order_items 1-to-0/1 order_item_refunds; products 1-to-many order_items.

## 8. Derived columns added
- website_sessions: `traffic_source` (utm_source, else organic_search / direct), `session_type` (New/Repeat), `is_converted` (1 if the session produced an order).
- order_items: `product_name`, `refund_amount_usd`, `is_refunded`, `item_type`, `margin_usd`.
- orders_mav: `refund_amount_usd`, `is_refunded`, `net_revenue_usd`, `margin_usd`, `primary_product_name`.
- order_item_refunds: `product_id`, `product_name`.
