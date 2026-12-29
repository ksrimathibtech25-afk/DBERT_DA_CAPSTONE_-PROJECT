WITH delivered_orders AS (
    SELECT
        c.customer_unique_id,
        strftime('%Y-%m-01', o.order_purchase_timestamp) AS order_month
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
),
cohort_activity AS (
    SELECT
        d.customer_unique_id,
        f.cohort_month,
        d.order_month,
        (
            (CAST(strftime('%Y', d.order_month) AS INTEGER) - CAST(strftime('%Y', f.cohort_month) AS INTEGER)) * 12
            + (CAST(strftime('%m', d.order_month) AS INTEGER) - CAST(strftime('%m', f.cohort_month) AS INTEGER))
        ) AS month_index
    FROM delivered_orders d
    INNER JOIN first_purchase f
        ON d.customer_unique_id = f.customer_unique_id
),
cohort_counts AS (
    SELECT
        cohort_month,
        month_index,
        COUNT(DISTINCT customer_unique_id) AS active_customers
    FROM cohort_activity
    GROUP BY cohort_month, month_index
),
cohort_sizes AS (
    SELECT
        cohort_month,
        active_customers AS cohort_size
    FROM cohort_counts
    WHERE month_index = 0
)
SELECT
    cc.cohort_month,
    cs.cohort_size,
    cc.month_index,
    cc.active_customers,
    ROUND(cc.active_customers * 100.0 / cs.cohort_size, 2) AS retention_rate_pct,
    ROUND(100.0 - (cc.active_customers * 100.0 / cs.cohort_size), 2) AS cumulative_churn_pct
FROM cohort_counts cc
INNER JOIN cohort_sizes cs
    ON cc.cohort_month = cs.cohort_month
ORDER BY cc.cohort_month, cc.month_index;