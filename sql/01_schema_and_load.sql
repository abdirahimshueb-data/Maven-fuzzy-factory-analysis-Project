-- =====================================================================
-- AnalystLab Africa | Week 2 | Track 1 | Maven Fuzzy Factory
-- 01_schema_and_load.sql  (MySQL 8; PostgreSQL notes in comments)
-- Load the CLEANED csv files produced by scripts/clean_data.py
-- =====================================================================
CREATE DATABASE IF NOT EXISTS maven_fuzzy_factory;
USE maven_fuzzy_factory;

DROP TABLE IF EXISTS order_item_refunds;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders_mav;
DROP TABLE IF EXISTS website_pageviews;
DROP TABLE IF EXISTS website_sessions;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    product_id    INT PRIMARY KEY,
    created_at    DATETIME NOT NULL,
    product_name  VARCHAR(100) NOT NULL
);

CREATE TABLE website_sessions (
    website_session_id INT PRIMARY KEY,
    created_at         DATETIME NOT NULL,
    user_id            INT NOT NULL,
    is_repeat_session  TINYINT NOT NULL,
    utm_source         VARCHAR(50),
    utm_campaign       VARCHAR(50),
    utm_content        VARCHAR(50),
    device_type        VARCHAR(20) NOT NULL,
    http_referer       VARCHAR(100),
    traffic_source     VARCHAR(50) NOT NULL,
    session_type       VARCHAR(10) NOT NULL,
    is_converted       TINYINT NOT NULL
);

CREATE TABLE website_pageviews (
    website_pageview_id INT PRIMARY KEY,
    created_at          DATETIME NOT NULL,
    website_session_id  INT NOT NULL,
    pageview_url        VARCHAR(100) NOT NULL,
    FOREIGN KEY (website_session_id) REFERENCES website_sessions(website_session_id)
);

CREATE TABLE orders_mav (
    order_id             INT PRIMARY KEY,
    created_at           DATETIME NOT NULL,
    website_session_id   INT NOT NULL,
    user_id              INT NOT NULL,
    primary_product_id   INT NOT NULL,
    items_purchased      INT NOT NULL,
    price_usd            DECIMAL(10,2) NOT NULL,
    cogs_usd             DECIMAL(10,2) NOT NULL,
    refund_amount_usd    DECIMAL(10,2) NOT NULL,
    is_refunded          TINYINT NOT NULL,
    net_revenue_usd      DECIMAL(10,2) NOT NULL,
    margin_usd           DECIMAL(10,2) NOT NULL,
    primary_product_name VARCHAR(100),
    FOREIGN KEY (website_session_id) REFERENCES website_sessions(website_session_id),
    FOREIGN KEY (primary_product_id) REFERENCES products(product_id)
);

CREATE TABLE order_items (
    order_item_id     INT PRIMARY KEY,
    created_at        DATETIME NOT NULL,
    order_id          INT NOT NULL,
    product_id        INT NOT NULL,
    is_primary_item   TINYINT NOT NULL,
    price_usd         DECIMAL(10,2) NOT NULL,
    cogs_usd          DECIMAL(10,2) NOT NULL,
    product_name      VARCHAR(100),
    refund_amount_usd DECIMAL(10,2) NOT NULL,
    is_refunded       TINYINT NOT NULL,
    item_type         VARCHAR(20),
    margin_usd        DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES orders_mav(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE order_item_refunds (
    order_item_refund_id INT PRIMARY KEY,
    created_at           DATETIME NOT NULL,
    order_item_id        INT NOT NULL,
    order_id             INT NOT NULL,
    refund_amount_usd    DECIMAL(10,2) NOT NULL,
    product_id           INT,
    product_name         VARCHAR(100),
    FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id),
    FOREIGN KEY (order_id) REFERENCES orders_mav(order_id)
);

-- ---- Load (change the path). Needs: SET GLOBAL local_infile = 1; and --local-infile=1 on the client
-- The cleaned files store 'none' (not NULL) where utm fields or http_referer were empty.
-- Order matters because of foreign keys.
LOAD DATA LOCAL INFILE 'data/cleaned/products.csv'           INTO TABLE products           FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/cleaned/website_sessions.csv'   INTO TABLE website_sessions   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/cleaned/website_pageviews.csv'  INTO TABLE website_pageviews  FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/cleaned/orders_mav.csv'         INTO TABLE orders_mav         FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/cleaned/order_items.csv'        INTO TABLE order_items        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/cleaned/order_item_refunds.csv' INTO TABLE order_item_refunds FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

-- PostgreSQL: replace LOAD DATA with  \copy products FROM 'data/cleaned/products.csv' CSV HEADER;  (same for the others),
-- DATETIME -> TIMESTAMP, TINYINT -> SMALLINT.
-- Note: the cleaned csv columns are in the same order as the CREATE TABLE definitions above.

-- Sanity check after loading
SELECT 'products' t, COUNT(*) n FROM products UNION ALL
SELECT 'website_sessions', COUNT(*) FROM website_sessions UNION ALL
SELECT 'website_pageviews', COUNT(*) FROM website_pageviews UNION ALL
SELECT 'orders_mav', COUNT(*) FROM orders_mav UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items UNION ALL
SELECT 'order_item_refunds', COUNT(*) FROM order_item_refunds;
