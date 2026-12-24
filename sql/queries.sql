-- name: monthly_sales
-- Is the restaurant growing or shrinking?
SELECT substr(o.order_date, 1, 7)                                  AS month,
       COUNT(DISTINCT o.order_id)                                  AS orders,
       ROUND(SUM(oi.quantity * m.price), 2)                        AS sales,
       ROUND(SUM(oi.quantity * m.price) / COUNT(DISTINCT o.order_id), 2) AS avg_order
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN menu_items m   ON m.item_id = oi.item_id
GROUP BY month
ORDER BY month;

-- name: sales_by_weekday
-- Which days are busiest? Averages per day, so an extra Friday in the
-- calendar doesn't make Fridays look better than they are.
WITH daily AS (
    SELECT o.order_date,
           SUM(oi.quantity * m.price) AS sales,
           COUNT(DISTINCT o.order_id) AS orders
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN menu_items m   ON m.item_id = oi.item_id
    GROUP BY o.order_date
)
SELECT CASE strftime('%w', order_date)
           WHEN '1' THEN 'Mon' WHEN '2' THEN 'Tue' WHEN '3' THEN 'Wed'
           WHEN '4' THEN 'Thu' WHEN '5' THEN 'Fri' WHEN '6' THEN 'Sat'
           ELSE 'Sun' END          AS weekday,
       ROUND(AVG(orders), 1)       AS avg_orders,
       ROUND(AVG(sales), 2)        AS avg_sales
FROM daily
GROUP BY strftime('%w', order_date)
ORDER BY (strftime('%w', order_date) + 6) % 7;

-- name: orders_per_server_hour
-- Does staffing match demand? Counts orders and scheduled server hours
-- separately, then joins, so neither one gets double counted.
WITH demand AS (
    SELECT order_hour AS hour, COUNT(*) AS orders
    FROM orders GROUP BY order_hour
),
supply AS (
    SELECT work_hour AS hour, SUM(servers) AS server_hours
    FROM staffing GROUP BY work_hour
)
SELECT s.hour,
       COALESCE(d.orders, 0)                                    AS orders,
       s.server_hours,
       ROUND(1.0 * COALESCE(d.orders, 0) / s.server_hours, 2)   AS orders_per_server_hour
FROM supply s
LEFT JOIN demand d ON d.hour = s.hour
ORDER BY s.hour;

-- name: item_performance
-- Which items sell most, and which actually make the most money?
WITH item_totals AS (
    SELECT m.item_name, m.category,
           SUM(oi.quantity)                             AS units,
           SUM(oi.quantity * m.price)                   AS sales,
           SUM(oi.quantity * (m.price - m.unit_cost))   AS gross_profit
    FROM order_items oi
    JOIN menu_items m ON m.item_id = oi.item_id
    GROUP BY m.item_id
)
SELECT item_name, category, units,
       ROUND(sales, 2)                           AS sales,
       ROUND(gross_profit, 2)                    AS gross_profit,
       ROUND(100.0 * gross_profit / sales, 1)    AS margin_pct,
       RANK() OVER (ORDER BY sales DESC)         AS sales_rank,
       RANK() OVER (ORDER BY gross_profit DESC)  AS profit_rank
FROM item_totals
ORDER BY gross_profit DESC;

-- name: drink_attach_rate
-- How often does an order include a drink, lunch versus dinner?
SELECT CASE WHEN o.order_hour < 17 THEN 'Before 5 PM' ELSE '5 PM and later' END AS period,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(EXISTS (
           SELECT 1 FROM order_items oi
           JOIN menu_items m ON m.item_id = oi.item_id
           WHERE oi.order_id = o.order_id AND m.category = 'Drink')), 1) AS pct_with_drink
FROM orders o
GROUP BY period
ORDER BY period DESC;
