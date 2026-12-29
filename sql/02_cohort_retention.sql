WITH delivered_orders AS (
    SELECT 
        c.customer_unique_id,
        strftime('%Y-%m', o.order_purchase_timestamp) AS order_month
    FROM orders o
    INNER JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
),
first_purchase AS (
    SELECT 
        customer_unique_id,
        MIN(order_month) AS cohort_month
    FROM delivered_orders
    GROUP BY customer_unique_id
)

-- Quick check: see the first 10 customers and their cohort month
SELECT *
FROM first_purchase
ORDER BY cohort_month
LIMIT 10;