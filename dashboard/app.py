import os
from dotenv import load_dotenv
import streamlit as st
import pandas as pd
import plotly.express as px
import json
import requests
import sys

from pathlib import Path
from sqlalchemy import text

# ------------------------------------------
# 1. PROJECT ROOT AND IMPORTS
# ------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables from the project-root .env file.
load_dotenv(PROJECT_ROOT / ".env")

# Local default; Docker Compose will override this with http://api:8000.
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

from src.database import engine
from src.analytics import (
    get_daily_demand,
    get_monthly_demand,
    get_peak_demand,
    get_minimum_demand,
    get_weekday_weekend_demand,
    get_monthly_anomalies,
    get_database_summary
)

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "germany_demand_with_anomaly_flags.csv"
)

CONFIG_PATH = PROJECT_ROOT / "models" / "model_config.json"

with open(CONFIG_PATH, "r") as file:
    config = json.load(file)

TARGET_COLUMN = config["target_column"]


# ------------------------------------------
# 2. PAGE CONFIGURATION
# ------------------------------------------

st.set_page_config(
    page_title="Smart Energy Prediction System",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Smart Energy Prediction System")

st.markdown(
    "### Electricity Demand Forecasting & Reliability Assessment"
)

st.info(
    "Dataset: Open Power System Data | Country: Germany | "
    "Forecast horizon: Next 1 hour"
)


# ------------------------------------------
# 3. LOAD DATA FROM POSTGRESQL
# ------------------------------------------

@st.cache_data
def load_data():

    query = text("""
        SELECT
            timestamp,
            country,
            demand_mw,
            is_anomaly
        FROM electricity_demand
        WHERE country = 'Germany'
        ORDER BY timestamp
    """)

    with engine.connect() as connection:
        data = pd.read_sql(query, connection)

    data["utc_timestamp"] = pd.to_datetime(
        data["timestamp"],
        utc=True
    )

    data["demand_mw"] = pd.to_numeric(data["demand_mw"])

    data = data.rename(
        columns={"demand_mw": TARGET_COLUMN}
    )

    # Anomaly scores remain sourced from the processed dataset.
    anomaly_data = pd.read_csv(DATA_PATH)

    anomaly_data["utc_timestamp"] = pd.to_datetime(
        anomaly_data["utc_timestamp"],
        utc=True
    )

    anomaly_data = anomaly_data[
        ["utc_timestamp", "anomaly_score"]
    ]

    data = data.merge(
        anomaly_data,
        on="utc_timestamp",
        how="left"
    )

    return data


try:
    df = load_data()

except Exception as error:
    st.error("Could not load data from PostgreSQL.")
    st.code(str(error))
    st.stop()


# ------------------------------------------
# 4. SIDEBAR NAVIGATION
# ------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a section",
    [
        "Overview",
        "Demand Analysis",
        "Anomaly Detection",
        "Demand Prediction",
        "Model Performance",
        "SQL Analytics"
    ]
)


# ------------------------------------------
# 5. OVERVIEW
# ------------------------------------------

if page == "Overview":

    st.header("Energy Analytics Dashboard")

    st.markdown(
        "Monitor electricity demand, model performance, "
        "data quality, and cross-region generalization."
    )

    germany_records = len(df)
    france_records = 50356
    germany_avg = df[TARGET_COLUMN].mean()
    france_avg = 53249.74
    anomaly_count = int(df["is_anomaly"].sum())

    st.subheader("System Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Germany Records", f"{germany_records:,}")
    col2.metric("France Records", f"{france_records:,}")
    col3.metric("Germany Average Demand", f"{germany_avg:,.0f} MW")
    col4.metric("Potential Anomalies", f"{anomaly_count:,}")

    st.divider()

    st.subheader("Cross-Region Demand Overview")

    country_data = pd.DataFrame({
        "Country": ["Germany", "France"],
        "Average Demand (MW)": [germany_avg, france_avg]
    })

    fig = px.bar(
        country_data,
        x="Country",
        y="Average Demand (MW)",
        text_auto=".2f",
        title="Average Electricity Demand by Country"
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    st.subheader("Germany: Historical Electricity Demand")

    fig = px.line(
        df.tail(720),
        x="utc_timestamp",
        y=TARGET_COLUMN,
        title="Hourly Electricity Demand — Latest 30 Days",
        labels={
            "utc_timestamp": "Date",
            TARGET_COLUMN: "Electricity Demand (MW)"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    st.subheader("Machine Learning Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric("Best Model", "XGBoost")
    col2.metric("Germany Test R²", "0.9948")
    col3.metric("France Cross-Region R²", "0.9625")

    st.divider()

    st.subheader("Platform Capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **Demand Forecasting**
        - Next-hour electricity demand prediction
        - XGBoost and Random Forest models
        - Historical demand analysis

        **Prediction Reliability**
        - Uncertainty interval estimation
        - Calibration performance assessment
        - Prediction error analysis
        """)

    with col2:
        st.markdown("""
        **Data Quality**
        - Historical anomaly detection
        - Potential unusual observation identification
        - Missing timestamp and data checks

        **Cross-Region Generalization**
        - Germany-trained model
        - France evaluation without retraining
        - Cross-country performance comparison
        """)

    st.caption(
        "Data source: Open Power System Data. "
        "Historical observations cover 2015–2020. "
        "Predictions are based on historical data, not live grid measurements."
    )


# ------------------------------------------
# 6. DEMAND ANALYSIS
# ------------------------------------------

elif page == "Demand Analysis":

    st.header("Electricity Demand Analysis")

    fig = px.line(
        df,
        x="utc_timestamp",
        y=TARGET_COLUMN,
        title="Historical Electricity Demand"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Demand Statistics")

    st.dataframe(
        df[TARGET_COLUMN].describe().to_frame(),
        width="stretch"
    )


# ------------------------------------------
# 7. ANOMALY DETECTION
# ------------------------------------------

elif page == "Anomaly Detection":

    st.header("Electricity Demand Anomaly Detection")

    anomalies = df[df["is_anomaly"] == True]

    col1, col2 = st.columns(2)

    col1.metric("Total Anomalies", f"{len(anomalies):,}")

    col2.metric(
        "Anomaly Percentage",
        f"{len(anomalies) / len(df) * 100:.2f}%"
    )

    fig = px.scatter(
        df.tail(1000),
        x="utc_timestamp",
        y=TARGET_COLUMN,
        color="is_anomaly",
        title="Demand Anomaly Visualization",
        color_discrete_map={
            True: "red",
            False: "blue"
        }
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Potential Anomalous Observations")

    st.dataframe(
        anomalies[
            ["utc_timestamp", TARGET_COLUMN, "anomaly_score"]
        ].tail(20),
        width="stretch"
    )

    st.caption(
        "Anomaly flags indicate unusual demand patterns, "
        "not necessarily incorrect or corrupted data."
    )


# ------------------------------------------
# 8. DEMAND PREDICTION
# ------------------------------------------

elif page == "Demand Prediction":

    st.header("Next-Hour Electricity Demand Prediction")

    st.write(
        "Generate a prediction using the latest 169 hourly "
        "observations from the historical Germany dataset."
    )

    if st.button("Predict Next-Hour Demand"):

        history = df.tail(169)

        payload = {
            "last_timestamp": (
                history["utc_timestamp"].iloc[-1].isoformat()
            ),
            "demand_history": history[TARGET_COLUMN].tolist()
        }

        try:
            response = requests.post(
                f"{API_URL.rstrip('/')}/predict",
                json=payload,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            st.success("Prediction generated successfully!")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Predicted Demand",
                f"{result['predicted_demand_mw']:,.2f} MW"
            )

            col2.metric(
                "Lower Bound",
                f"{result['uncertainty_interval']['lower_bound_mw']:,.2f} MW"
            )

            col3.metric(
                "Upper Bound",
                f"{result['uncertainty_interval']['upper_bound_mw']:,.2f} MW"
            )

            st.write(
                "**Prediction Timestamp:**",
                result["prediction_timestamp"]
            )

            st.write(
                "**Prediction Horizon:**",
                result["prediction_horizon"]
            )

            st.info(
                "The uncertainty interval is based on the separate "
                "calibration model. Its nominal calibration target is 90%."
            )

        except requests.exceptions.RequestException as error:
            st.error(
                "Could not connect to the prediction API. "
                "Make sure the FastAPI server is running."
            )
            st.code(str(error))


# ------------------------------------------
# 9. MODEL PERFORMANCE
# ------------------------------------------

elif page == "Model Performance":

    st.header("Machine Learning Model Performance")

    st.subheader("Germany: Model Comparison")

    performance = pd.DataFrame({
        "Model": ["Random Forest", "XGBoost"],
        "MAE (MW)": [543.70, 527.73],
        "RMSE (MW)": [745.39, 709.54],
        "R² Score": [0.994265, 0.994803]
    })

    st.dataframe(
        performance,
        width="stretch",
        hide_index=True
    )

    fig = px.bar(
        performance,
        x="Model",
        y="MAE (MW)",
        title="Germany: Model Comparison — Mean Absolute Error",
        text_auto=".2f"
    )

    st.plotly_chart(fig, width="stretch")

    st.success(
        "XGBoost is the best-performing model based on the "
        "German held-out test results."
    )

    st.subheader("Prediction Reliability")

    col1, col2 = st.columns(2)

    col1.metric("Nominal Interval Target", "90%")
    col2.metric("Observed Test Coverage", "84.64%")

    st.caption(
        "Observed coverage is below the nominal 90% target. "
        "Prediction intervals are estimates and do not guarantee "
        "90% coverage on future observations."
    )

    st.divider()

    st.subheader("Cross-Region Generalization")

    st.write(
        "The XGBoost model trained on Germany's electricity demand "
        "was evaluated on France's demand without retraining."
    )

    cross_region_path = (
        PROJECT_ROOT / "data" / "processed"
        / "cross_region_evaluation.csv"
    )

    if cross_region_path.exists():

        cross_region = pd.read_csv(cross_region_path)

        st.dataframe(
            cross_region,
            width="stretch",
            hide_index=True
        )

        fig = px.bar(
            cross_region,
            x="Country",
            y="MAE_MW",
            title="Cross-Region Comparison — Mean Absolute Error",
            text_auto=".2f"
        )

        st.plotly_chart(fig, width="stretch")

        st.info(
            "The Germany-trained model achieves an R² score of "
            "0.9625 on France. However, prediction errors are "
            "higher than on the German test dataset."
        )

    else:
        st.warning("Cross-region evaluation file was not found.")

    st.divider()

    st.subheader("France: Data Quality Assessment")

    st.warning(
        "Potential data-quality issue detected: "
        "France recorded electricity demand of 158,000 MW "
        "on 7 July 2020 at 17:00 UTC."
    )

    st.metric(
        "Observation Requiring Investigation",
        "158,000 MW"
    )

    st.caption(
        "This observation is flagged for investigation because "
        "it is substantially higher than the surrounding readings. "
        "It has not been confirmed as an incorrect measurement."
    )


# ------------------------------------------
# 10. SQL ANALYTICS
# ------------------------------------------

elif page == "SQL Analytics":

    st.header("SQL-Based Energy Analytics")

    st.markdown(
        "Explore daily, monthly, peak, weekday/weekend and anomaly "
        "statistics calculated directly from PostgreSQL."
    )

    if st.button("Refresh SQL Analytics"):
        st.cache_data.clear()
        st.rerun()

    try:

        # Database summary KPIs
        summary = get_database_summary()

        if summary.empty:
            st.warning("No Germany records were returned by PostgreSQL.")

        else:
            summary_row = summary.iloc[0]

            st.subheader("PostgreSQL Database Summary")

            col1, col2, col3, col4, col5 = st.columns(5)

            col1.metric(
                "Total Records",
                f"{int(summary_row['total_records']):,}"
            )

            col2.metric(
                "Average Demand",
                f"{summary_row['average_demand']:,.2f} MW"
            )

            col3.metric(
                "Peak Demand",
                f"{summary_row['maximum_demand']:,.0f} MW"
            )

            col4.metric(
                "Minimum Demand",
                f"{summary_row['minimum_demand']:,.0f} MW"
            )

            col5.metric(
                "Potential Anomalies",
                f"{int(summary_row['anomaly_count']):,}"
            )

        st.divider()

        # Daily demand
        st.subheader("Daily Electricity Demand")

        daily_data = get_daily_demand()

        if not daily_data.empty:

            daily_data["demand_date"] = pd.to_datetime(
                daily_data["demand_date"]
            )

            daily_fig = px.line(
                daily_data,
                x="demand_date",
                y="average_demand",
                title="Daily Average Electricity Demand",
                labels={
                    "demand_date": "Date",
                    "average_demand": "Average Demand (MW)"
                }
            )

            st.plotly_chart(daily_fig, width="stretch")

            with st.expander("View daily demand records"):
                st.dataframe(
                    daily_data,
                    width="stretch",
                    hide_index=True
                )

        st.divider()

        # Monthly demand
        st.subheader("Monthly Electricity Demand")

        monthly_data = get_monthly_demand()

        if not monthly_data.empty:

            monthly_data["month"] = pd.to_datetime(
                monthly_data["month"],
                utc=True
            )

            monthly_fig = px.line(
                monthly_data,
                x="month",
                y="average_demand",
                markers=True,
                title="Monthly Average Electricity Demand",
                labels={
                    "month": "Month",
                    "average_demand": "Average Demand (MW)"
                }
            )

            st.plotly_chart(monthly_fig, width="stretch")

            with st.expander("View monthly demand records"):
                st.dataframe(
                    monthly_data,
                    width="stretch",
                    hide_index=True
                )

        st.divider()

        # Peak and minimum demand
        st.subheader("Peak and Minimum Demand")

        peak_data = get_peak_demand()
        minimum_data = get_minimum_demand()

        col1, col2 = st.columns(2)

        if not peak_data.empty:
            peak_row = peak_data.iloc[0]

            col1.metric(
                "Highest Recorded Demand",
                f"{peak_row['demand_mw']:,.0f} MW"
            )

            col1.write(
                f"Timestamp: {peak_row['timestamp']}"
            )

        if not minimum_data.empty:
            minimum_row = minimum_data.iloc[0]

            col2.metric(
                "Lowest Recorded Demand",
                f"{minimum_row['demand_mw']:,.0f} MW"
            )

            col2.write(
                f"Timestamp: {minimum_row['timestamp']}"
            )

        st.divider()

        # Weekday versus weekend
        st.subheader("Weekday vs Weekend Demand")

        weekday_data = get_weekday_weekend_demand()

        if not weekday_data.empty:

            weekday_fig = px.bar(
                weekday_data,
                x="day_type",
                y="average_demand",
                text_auto=".2f",
                title="Average Electricity Demand: Weekday vs Weekend",
                labels={
                    "day_type": "Day Type",
                    "average_demand": "Average Demand (MW)"
                }
            )

            st.plotly_chart(weekday_fig, width="stretch")

            st.dataframe(
                weekday_data,
                width="stretch",
                hide_index=True
            )

        st.divider()

        # Monthly anomaly analysis
        st.subheader("Monthly Anomaly Analysis")

        anomaly_data = get_monthly_anomalies()

        if not anomaly_data.empty:

            anomaly_data["month"] = pd.to_datetime(
                anomaly_data["month"],
                utc=True
            )

            anomaly_fig = px.bar(
                anomaly_data,
                x="month",
                y="anomaly_count",
                title="Monthly Potential Anomaly Counts",
                labels={
                    "month": "Month",
                    "anomaly_count": "Potential Anomalies"
                }
            )

            st.plotly_chart(anomaly_fig, width="stretch")

            st.dataframe(
                anomaly_data,
                width="stretch",
                hide_index=True
            )

        st.caption(
            "All SQL analytics in this section are calculated from "
            "the electricity_demand table in PostgreSQL. "
            "Anomaly flags represent potentially unusual observations, "
            "not confirmed data errors."
        )

    except Exception as error:

        st.error("Unable to retrieve SQL analytics from PostgreSQL.")

        st.code(str(error))