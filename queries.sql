-- Each query starts with a "-- name:" line. run_queries.py runs them one by one.

-- name: Revenue by product category
SELECT p.category,
       SUM(o.quantity)                       AS units_sold,
       ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- name: Top 5 customers by revenue
SELECT o.customer,
       COUNT(*)                              AS orders,
       ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY o.customer
ORDER BY revenue DESC
LIMIT 5;

-- name: Orders and revenue per month
SELECT strftime('%Y-%m', o.order_date)       AS month,
       COUNT(*)                              AS orders,
       ROUND(SUM(o.quantity * p.unit_price), 2) AS revenue
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY month
ORDER BY month;

-- name: Average order value by country (countries with at least 5 orders)
SELECT o.country,
       COUNT(*)                              AS orders,
       ROUND(AVG(o.quantity * p.unit_price), 2) AS avg_order_value
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY o.country
HAVING COUNT(*) >= 5
ORDER BY avg_order_value DESC;
