# DBERT_DA_CAPSTONE_-PROJECT
Building a reproducible analytical report and SQL + Python EDA repository answering revenue retention, cohort churn, and anomaly diagnostics on Brazilian E-Commerce Public Dataset.
# Olist E-Commerce SQL & Python Analytics Pipeline

An end-to-end, reproducible data analytics pipeline built with **SQLite**, **SQL**, and **Python** using the [Brazilian E-Commerce Public Dataset (Olist)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). This project evaluates customer cohort retention, cumulative churn, and daily revenue anomalies.

## Project Structure

```text
DBERT_DA_CAPSTONE_-PROJECT/
├── data/
│   ├── raw/                 # Raw Olist CSV files (ignored by Git)
│   └── processed/           # Local SQLite database olist.db (ignored by Git)
├── sql/
│   ├── 01_explore_and_join.sql
│   ├── 02_cohort_retention.sql
│   └── 03_daily_revenue_anomalies.sql
├── src/
│   ├── inspect_data.py      # Checks row counts, nulls, and customer_unique_id keys
│   ├── load_db.py           # Loads the 3 core CSVs into SQLite
│   └── visualize_results.py # Exports SQL outputs to CSV and generates charts
├── outputs/
│   ├── cohort_retention.csv
│   ├── cohort_retention_heatmap.png
│   ├── daily_revenue_anomalies.csv
│   └── daily_revenue_anomalies.png
├── requirements.txt
└── README.md
