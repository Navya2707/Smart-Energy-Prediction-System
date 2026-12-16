import pandas as pd
from sqlalchemy import text
from src.database import engine


# ------------------------------------------
# 1. DAILY ELECTRICITY DEMAND (UTC)
# ------------------------------------------

def get_daily_demand():

    query = text("""
        SELECT
            DATE(timestamp AT TIME ZONE 'UTC') AS demand_date,
            ROUND(AVG(demand_mw), 2) AS average_demand,
            ROUND(MAX(demand_mw), 2) AS peak_demand,
            ROUND(MIN(demand_mw), 2) AS minimum_demand
        FROM electricity_demand
        WHERE country = 'Germany'
        GROUP BY DATE(timestamp AT TIME ZONE 'UTC')
        ORDER BY demand_date;
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


# ------------------------------------------
# 2. MONTHLY ELECTRICITY DEMAND (UTC)
# ------------------------------------------

def get_monthly_demand():

    query = text("""
        SELECT
            DATE_TRUNC(
                'month',
                timestamp AT TIME ZONE 'UTC'
            ) AS month,
            ROUND(AVG(demand_mw), 2) AS average_demand,
            ROUND(MAX(demand_mw), 2) AS peak_demand
        FROM electricity_demand
        WHERE country = 'Germany'
        GROUP BY DATE_TRUNC(
            'month',
            timestamp AT TIME ZONE 'UTC'
        )
        ORDER BY month;
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


# ------------------------------------------
# 3. PEAK AND MINIMUM DEMAND
# ------------------------------------------

def get_peak_demand():

    query = text("""
        SELECT
            timestamp,
            demand_mw,
            country
        FROM electricity_demand
        WHERE country = 'Germany'
        ORDER BY demand_mw DESC
        LIMIT 1;
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


def get_minimum_demand():

    query = text("""
        SELECT
            timestamp,
            demand_mw,
            country
        FROM electricity_demand
        WHERE country = 'Germany'
        ORDER BY demand_mw ASC
        LIMIT 1;
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


# ------------------------------------------
# 4. WEEKDAY VS WEEKEND DEMAND (UTC)
# ------------------------------------------

def get_weekday_weekend_demand():

    query = text("""
        SELECT
            CASE
                WHEN EXTRACT(
                    ISODOW FROM timestamp AT TIME ZONE 'UTC'
                ) IN (6, 7)
                THEN 'Weekend'
                ELSE 'Weekday'
            END AS day_type,

            ROUND(AVG(demand_mw), 2) AS average_demand

        FROM electricity_demand
        WHERE country = 'Germany'

        GROUP BY day_type
        ORDER BY day_type;
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


# ------------------------------------------
# 5. MONTHLY ANOMALY COUNTS (UTC)
# ------------------------------------------

def get_monthly_anomalies():

    query = text("""
        SELECT
            DATE_TRUNC(
                'month',
                timestamp AT TIME ZONE 'UTC'
            ) AS month,

            COUNT(*) FILTER (
                WHERE is_anomaly = TRUE
            ) AS anomaly_count,

            COUNT(*) AS total_records

        FROM electricity_demand
        WHERE country = 'Germany'

        GROUP BY DATE_TRUNC(
            'month',
            timestamp AT TIME ZONE 'UTC'
        )
        ORDER BY month;
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


# ------------------------------------------
# 6. DATABASE SUMMARY
# ------------------------------------------

def get_database_summary():

    query = text("""
        SELECT
            COUNT(*) AS total_records,
            ROUND(AVG(demand_mw), 2) AS average_demand,
            ROUND(MAX(demand_mw), 2) AS maximum_demand,
            ROUND(MIN(demand_mw), 2) AS minimum_demand,

            COUNT(*) FILTER (
                WHERE is_anomaly = TRUE
            ) AS anomaly_count

        FROM electricity_demand
        WHERE country = 'Germany';
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)