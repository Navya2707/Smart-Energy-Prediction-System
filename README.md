# Smart Energy Prediction System

### Reliability-Aware Electricity Demand Forecasting, Anomaly Detection & Cross-Region Evaluation

## Overview

The **Smart Energy Prediction System** is a data-driven electricity demand forecasting and analytics platform designed to predict energy consumption, evaluate prediction reliability, identify unusual demand patterns, and assess model generalization across different geographical regions.

The project uses historical electricity demand data from Open Power System Data (OPSD) and integrates Machine Learning, data engineering, SQL analytics, REST API development, and interactive visualization.

The system focuses on Germany for model training and testing, with France used for cross-region evaluation.

## Key Features

- **Electricity Demand Forecasting:** Predicts electricity demand for the next hour using XGBoost and Random Forest.
- **Prediction Reliability Assessment:** Generates uncertainty intervals to communicate prediction confidence.
- **Anomaly Detection:** Identifies potentially unusual electricity demand observations using historical weekly patterns and robust statistical methods.
- **Cross-Region Evaluation:** Evaluates a Germany-trained model on France electricity demand data.
- **Data Quality Assessment:** Identifies suspicious observations and missing hourly records.
- **SQL Analytics:** Performs daily, monthly, peak-demand, weekday/weekend, and anomaly analysis using PostgreSQL.
- **REST API:** Provides electricity demand predictions through FastAPI.
- **Interactive Dashboard:** Displays energy trends, anomalies, predictions, and model performance using Streamlit.
- **Business Intelligence:** Provides a three-page analytical report using Power BI.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn, XGBoost |
| Statistical Analysis | Median Absolute Deviation (MAD) |
| Database | PostgreSQL |
| Database Integration | SQLAlchemy |
| Backend | FastAPI |
| API Testing | Swagger UI |
| Dashboard | Streamlit |
| Business Intelligence | Microsoft Power BI |
| Development Tools | VS Code, Jupyter Notebook, Git |

## Dataset

**Source:** Open Power System Data (OPSD)

**Dataset:** Time Series 2020-10-06

**File:** `time_series_60min_singleindex.csv`

The dataset contains hourly electricity demand and other power-system time series from multiple European countries.

### Selected Demand Columns

- Germany: `DE_load_actual_entsoe_transparency`
- France: `FR_load_actual_entsoe_transparency`

### Dataset Characteristics

- Original dataset dimensions: 50,401 rows × 300 columns.
- Time period: December 2014 – September 2020.
- Frequency: Hourly.
- Primary forecasting region: Germany.
- Cross-region evaluation: France.

Only existing historical public data is used. No synthetic electricity demand records are generated.

## System Architecture

```text
              Open Power System Data
                       |
                       v
               Data Ingestion
                       |
                       v
             Data Preprocessing
                       |
                       v
             Exploratory Analysis
                       |
                       v
              Feature Engineering
                       |
                       v
              Machine Learning
                /          \
               v            v
         Random Forest    XGBoost
               \            /
                \          /
                 v        v
              Model Evaluation
                       |
           +-----------+-----------+
           |           |           |
           v           v           v
       Uncertainty  Anomaly    Cross-Region
       Assessment  Detection   Evaluation
           |           |           |
           +-----------+-----------+
                       |
                       v
                PostgreSQL
                       |
             +---------+---------+
             |                   |
             v                   v
          FastAPI             SQL Analytics
             |                   |
             v                   v
         Predictions          Streamlit
                                 |
                                 v
                              Power BI
```

## Machine Learning Methodology

### 1. Exploratory Data Analysis

Performed:
- Dataset inspection and preprocessing.
- Missing-value analysis.
- Electricity demand distribution analysis.
- Hourly and daily demand patterns.
- Monthly electricity demand trends.
- Weekday versus weekend demand comparison.

### 2. Feature Engineering

The forecasting model uses the following features:

- Hour
- Day of week
- Month
- Weekend indicator
- Current electricity demand
- Previous-hour demand (`lag_1`)
- Previous-day demand (`lag_24`)
- Previous-week demand (`lag_168`)

**Prediction Target:** Electricity demand for the next hour.

### 3. Model Training

Two machine learning models were developed:

- Random Forest Regressor
- XGBoost Regressor

A chronological 80:20 training and testing split was used without shuffling to preserve the time-series order.

### 4. Model Performance

| Metric | Random Forest | XGBoost |
|---|---:|---:|
| MAE (MW) | 543.70 | 527.73 |
| RMSE (MW) | 745.39 | 709.54 |
| R² Score | 0.9943 | 0.9948 |

**Best-performing model:** XGBoost.

XGBoost achieved lower MAE and RMSE than Random Forest on the Germany test dataset.

### 5. Prediction Uncertainty

A separate calibration model was implemented to estimate prediction uncertainty.

| Metric |