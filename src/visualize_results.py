import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Paths
ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "olist.db"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

with sqlite3.connect(DB_PATH) as conn:
    # ---------------------------------------------------------
    # A. COHORT RETENTION CSV + HEATMAP
    # ---------------------------------------------------------
    cohort_sql = (SQL_DIR / "02_cohort_retention.sql").read_text(encoding="utf-8")
    cohort_df = pd.read_sql_query(cohort_sql, conn)
    cohort_df.to_csv(OUT_DIR / "cohort_retention.csv", index=False)

    # Pivot into a matrix: rows = cohort_month, cols = month_index, values = retention %
    # Skip month_index == 0 in color scaling (optional) or keep it so 100% is visible
    pivot_df = cohort_df.pivot(
        index="cohort_month",
        columns="month_index",
        values="retention_rate_pct"
    )

    plt.figure(figsize=(14, 8))
    sns.heatmap(
        pivot_df,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        vmin=0,
        vmax=5,  # Cap at 5% so the small repeat-buyer rates (0.2%–2%) actually show color contrast!
        cbar_kws={"label": "Retention Rate (%)"}
    )
    plt.title("Olist Customer Cohort Retention Rate (%) — Monthly", fontsize=14, fontweight="bold")
    plt.xlabel("Months Since First Purchase (month_index)")
    plt.ylabel("Cohort Month (First Purchase)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "cohort_retention_heatmap.png", dpi=150)
    plt.close()
    print("Saved: outputs/cohort_retention.csv & outputs/cohort_retention_heatmap.png")

    # ---------------------------------------------------------
    # B. DAILY REVENUE ANOMALIES CSV + TIME-SERIES CHART
    # ---------------------------------------------------------
    anomaly_sql = (SQL_DIR / "03_daily_revenue_anomalies.sql").read_text(encoding="utf-8")
    anomalies_df = pd.read_sql_query(anomaly_sql, conn)
    anomalies_df.to_csv(OUT_DIR / "daily_revenue_anomalies.csv", index=False)

    # Full daily series so the line chart isn't broken by filtering out NORMAL days
    daily_sql = """
    WITH daily_revenue AS (
        SELECT
            strftime('%Y-%m-%d', o.order_purchase_timestamp) AS order_date,
            ROUND(SUM(oi.price), 2) AS daily_revenue
        FROM orders o
        INNER JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY order_date
    )
    SELECT
        order_date,
        daily_revenue,
        ROUND(
            AVG(daily_revenue) OVER (
                ORDER BY order_date
                ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
            ), 2
        ) AS rolling_30d_avg
    FROM daily_revenue
    ORDER BY order_date;
    """
    daily_df = pd.read_sql_query(daily_sql, conn)
    daily_df["order_date"] = pd.to_datetime(daily_df["order_date"])
    anomalies_df["order_date"] = pd.to_datetime(anomalies_df["order_date"])

    plt.figure(figsize=(14, 6))
    plt.plot(daily_df["order_date"], daily_df["daily_revenue"], color="steelblue", alpha=0.5, label="Daily Revenue")
    plt.plot(daily_df["order_date"], daily_df["rolling_30d_avg"], color="navy", linewidth=2, label="30-Day Rolling Avg")

    spikes = anomalies_df[anomalies_df["anomaly_flag"] == "SPIKE"]
    drops = anomalies_df[anomalies_df["anomaly_flag"] == "DROP"]
    plt.scatter(spikes["order_date"], spikes["daily_revenue"], color="crimson", s=35, zorder=5, label="Spike (>= +50%)")
    plt.scatter(drops["order_date"], drops["daily_revenue"], color="darkorange", s=35, zorder=5, label="Drop (<= -50%)")

    plt.title("Olist Daily Revenue with 30-Day Rolling Average & Anomalies", fontsize=14, fontweight="bold")
    plt.xlabel("Order Date")
    plt.ylabel("Daily Product Revenue (BRL)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT_DIR / "daily_revenue_anomalies.png", dpi=150)
    plt.close()
    print("Saved: outputs/daily_revenue_anomalies.csv & outputs/daily_revenue_anomalies.png")