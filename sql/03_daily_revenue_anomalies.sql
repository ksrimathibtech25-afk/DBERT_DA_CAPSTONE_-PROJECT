WITH daily_revenue AS (
    SELECT
        strftime('%Y-%m-%d', o.order_purchase_timestamp) AS order_date,
        COUNT(DISTINCT o.order_id) AS total_orders,
        ROUND(SUM(oi.price), 2) AS daily_revenue
    FROM orders o
    INNER JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY order_date
),
rolling_stats AS (
    SELECT
        order_date,
        total_orders,
        daily_revenue,
        ROUND(
            AVG(daily_revenue) OVER (
                ORDER BY order_date
                ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
            ), 2
        ) AS rolling_30d_avg
    FROM daily_revenue
)
SELECT
    order_date,
    total_orders,
    daily_revenue,
    rolling_30d_avg,
    ROUND((daily_revenue - rolling_30d_avg) * 100.0 / NULLIF(rolling_30d_avg, 0), 2) AS pct_diff_from_avg,
    CASE
        WHEN daily_revenue >= rolling_30d_avg * 1.5 THEN 'SPIKE'
        WHEN daily_revenue <= rolling_30d_avg * 0.5 THEN 'DROP'
        ELSE 'NORMAL'
    END AS anomaly_flag
FROM rolling_stats
WHERE anomaly_flag != 'NORMAL'
ORDER BY order_date;