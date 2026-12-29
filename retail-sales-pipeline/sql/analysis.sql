-- Monthly revenue
SELECT substr(order_date, 1, 7) AS month,
       COUNT(*)                 AS orders,
       SUM(amount)              AS revenue
FROM fact_sales
GROUP BY month
ORDER BY month;

-- Revenue by category
SELECT p.category,
       SUM(s.amount) AS revenue
FROM fact_sales s
JOIN dim_product p ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- Top customer in each city
WITH totals AS (
    SELECT c.city, c.customer_name, SUM(s.amount) AS revenue
    FROM fact_sales s
    JOIN dim_customer c ON c.customer_id = s.customer_id
    GROUP BY c.city, c.customer_id, c.customer_name
), ranked AS (
    SELECT *, RANK() OVER (PARTITION BY city ORDER BY revenue DESC) AS position
    FROM totals
)
SELECT city, customer_name, revenue
FROM ranked
WHERE position = 1
ORDER BY revenue DESC;
-- Top 3 products by revenue
SELECT p.product_name,
       SUM(s.amount) AS revenue
FROM fact_sales s
JOIN dim_product p ON p.product_id = s.product_id
GROUP BY p.product_name
ORDER BY revenue DESC
LIMIT 3;