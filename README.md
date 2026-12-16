# Smart Energy Prediction System

### Reliability-Aware Electricity Demand Forecasting, Anomaly Detection & Cross-Region Evaluation

[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red.svg)](https://streamlit.io/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-blue.svg)](https://www.postgresql.org/)
[![XGBoost](https://img.shields.io/badge/ML-XGBoost-orange.svg)](https://xgboost.readthedocs.io/)
[![Docker](https://img.shields.io/badge/Deployment-Docker-blue.svg)](https://www.docker.com/)

## Overview

The **Smart Energy Prediction System** is a data-driven electricity demand forecasting and analytics platform designed to predict energy consumption, evaluate prediction reliability, identify unusual demand patterns, and assess model generalization across different geographical regions.

The project integrates Machine Learning, Data Analytics, Data Engineering, SQL, REST API development, and Business Intelligence into an end-to-end application.

Historical electricity demand data from Open Power System Data (OPSD) is used for model development and evaluation.

Germany is used for model training and testing, while France is used for cross-region evaluation.

## Key Features

- **Electricity Demand Forecasting:** Predicts electricity demand for the next hour using XGBoost and Random Forest.
- **Prediction Reliability Assessment:** Generates uncertainty intervals to communicate prediction uncertainty.
- **Anomaly Detection:** Identifies potentially unusual electricity demand observations using historical weekly patterns and robust statistical methods.
- **Cross-Region Evaluation:** Evaluates a Germany-trained model on France electricity demand data.
- **Data Quality Assessment:** Identifies missing observations and potentially suspicious demand values.
- **ETL Pipeline:** Extracts, validates, transforms, and loads processed electricity demand records into PostgreSQL.
- **SQL Analytics:** Performs daily, monthly, peak-demand, weekday/weekend, and anomaly analysis.
- **REST API:** Provides electricity demand predictions through FastAPI.
- **Interactive Dashboard:** Displays energy trends, anomalies, predictions, and model performance using Streamlit.
- **Business Intelligence:** Provides a three-page analytical report using Power BI.
- **Containerization:** Uses Docker and Docker Compose to run the API and dashboard.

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
| API Testing | Swagger UI, Pytest |
| Dashboard | Streamlit |
| Business Intelligence | Microsoft Power BI |
| Containerization | Docker, Docker Compose |
| Development Tools | VS Code, Jupyter Notebook, Git, GitHub |

## Dataset

**Source:** Open Power System Data (OPSD)

**Dataset:** Time Series 2020-10-06

**File:** `time_series_60min_singleindex.csv`

The dataset contains hourly electricity demand and other power-system time series from multiple European countries.

### Selected Demand Columns

- Germany: `DE_load_actual_entsoe_transparency`
- France: `FR_load_actual_entsoe_transparency`

### Dataset Characteristics

| Attribute | Details |
|---|---|
| Original dimensions | 50,401 rows × 300 columns |
| Time period | December 2014 – September 2020 |
| Frequency | Hourly |
| Primary forecasting region | Germany |
| Cross-region evaluation | France |

Only existing historical public data is used. No synthetic electricity demand records are generated.

The original dataset is not included in this GitHub repository because of its size. It must be downloaded separately and placed inside `data/raw/`.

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
          +---------------+---------------+
          |               |               |
          v               v               v
      Uncertainty      Anomaly       Cross-Region
      Assessment     Detection       Evaluation
          |               |               |
          +---------------+---------------+
                          |
                          v
                     PostgreSQL
                          |
               +----------+----------+
               |                     |
               v                     v
             FastAPI             SQL Analytics
               |                     |
               v                     v
          Predictions             Streamlit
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

| Feature | Description |
|---|---|
| `hour` | Hour of the prediction timestamp |
| `day_of_week` | Day of the week |
| `month` | Prediction month |
| `is_weekend` | Weekend indicator |
| `current_demand` | Current electricity demand |
| `lag_1` | Previous-hour demand |
| `lag_24` | Previous-day demand |
| `lag_168` | Previous-week demand |

**Prediction Target:** Electricity demand for the next hour.

### 3. Model Training

Two machine learning models were developed:

- Random Forest Regressor
- XGBoost Regressor

A chronological 80:20 training and testing split was used without shuffling to preserve time-series order.

| Dataset | Records |
|---|---:|
| Training | 40,184 |
| Testing | 10,047 |
| Total | 50,231 |

### 4. Model Performance

| Metric | Random Forest | XGBoost |
|---|---:|---:|
| MAE (MW) | 543.70 | 527.73 |
| RMSE (MW) | 745.39 | 709.54 |
| R² Score | 0.9943 | 0.9948 |

**Best-performing model: XGBoost**

XGBoost achieved lower MAE and RMSE than Random Forest on the Germany test dataset.

### 5. Prediction Uncertainty Assessment

A separate calibration model was implemented to estimate prediction uncertainty.

| Metric | Result |
|---|---:|
| Nominal interval target | 90% |
| Calibration interval half-width | 961.60 MW |
| Average test interval width | 1,923.20 MW |
| Observed test coverage | 84.64% |

The uncertainty interval communicates the range around the point prediction.

The observed test coverage is lower than the nominal 90% target. Therefore, the intervals should not be interpreted as guaranteed confidence bounds.

### 6. Anomaly Detection

A robust statistical anomaly detection approach was implemented using historical weekly demand patterns.

The method compares demand observations with the corresponding hour from previous weeks and uses Median Absolute Deviation (MAD) to identify potentially unusual observations.

| Metric | Result |
|---|---:|
| Total eligible observations | 49,728 |
| Detected anomalies | 3,703 |
| Anomaly percentage | 7.45% |

Detected anomalies represent potentially unusual demand patterns and are not automatically confirmed data errors.

### 7. Cross-Region Evaluation

A model trained using Germany electricity demand data was evaluated on France electricity demand data to investigate geographical generalization.

| Metric | Germany | France |
|---|---:|---:|
| MAE (MW) | 527.73 | 1,584.50 |
| RMSE (MW) | 709.54 | 2,255.30 |
| R² Score | 0.9948 | 0.9625 |

The results show that the Germany-trained model maintains predictive performance on France data, although its errors increase.

This experiment demonstrates the importance of evaluating forecasting models across different geographical regions.

## Database and ETL Pipeline

PostgreSQL is used to store historical electricity demand records and anomaly information.

### Database Table

`electricity_demand`

| Column | Description |
|---|---|
| id | Primary key |
| timestamp | Electricity demand timestamp |
| country | Country identifier |
| demand_mw | Electricity demand in MW |
| is_anomaly | Anomaly indicator |
| created_at | Record creation timestamp |

### ETL Workflow

1. Extract processed electricity demand data.
2. Validate timestamps and demand values.
3. Check missing values and duplicate timestamps.
4. Transform records into the database structure.
5. Load validated records into PostgreSQL.
6. Maintain pipeline logs.

**Database Summary:**

- Total Germany records: 50,400
- Average demand: 55,492.47 MW
- Maximum demand: 77,549 MW
- Minimum demand: 31,307 MW
- Detected anomalies: 3,703

### SQL Analytics

The analytics module provides:

- Daily electricity demand.
- Monthly electricity demand.
- Peak demand identification.
- Minimum demand identification.
- Weekday versus weekend comparison.
- Monthly anomaly analysis.
- Database summary statistics.

## FastAPI Backend

The FastAPI backend exposes the trained XGBoost model through a REST API.

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health check |
| POST | `/predict` | Generate next-hour electricity demand prediction |

### API Documentation

Once the API is running, interactive Swagger documentation is available at:

`http://127.0.0.1:8000/docs`

### Prediction Response

The prediction endpoint returns:

- Prediction timestamp.
- Predicted electricity demand.
- Lower uncertainty bound.
- Upper uncertainty bound.
- Forecast horizon.

The API uses 169 consecutive hourly demand-history values to construct the required forecasting features.

## Streamlit Dashboard

The Streamlit dashboard provides an interactive interface for exploring the forecasting system.

### Dashboard Sections

1. **Overview:** Key electricity demand statistics and project summary.
2. **Demand Analysis:** Historical demand trends and patterns.
3. **Anomaly Detection:** Potentially unusual demand observations.
4. **Demand Prediction:** Next-hour demand prediction and uncertainty interval.
5. **Model Performance:** Random Forest and XGBoost evaluation metrics.
6. **SQL Analytics:** Database-backed analytical insights.

### Run the Dashboard

```bash
streamlit run dashboard/app.py
```

Dashboard URL:

`http://localhost:8501`

The FastAPI backend must also be running for prediction functionality.

## Power BI Report

A three-page Power BI report was developed to communicate analytical findings.

### Report Pages

**Page 1 – Energy Demand Overview**
- Average electricity demand.
- Total demand records.
- Anomaly count.
- Monthly average demand.
- Monthly anomaly trends.
- Year slicer.

**Page 2 – Model Performance**
- Random Forest evaluation.
- XGBoost evaluation.
- MAE, RMSE, and R² comparisons.
- Prediction interval coverage.

**Page 3 – Cross-Region & Data Quality**
- Germany versus France model evaluation.
- Cross-region performance comparison.
- Anomaly statistics.
- France data-quality investigation.

Power BI file:

`powerbi/Smart_Energy_Prediction_System.pbix`

## Project Structure

```text
Smart-Energy-Prediction-System/
│
├── data/
│   ├── raw/
│   └── processed/
│       ├── germany_demand_with_anomaly_flags.csv
│       ├── cross_region_comparison.csv
│       └── cross_region_evaluation.csv
│
├── notebooks/
│   └── 01_dataset_exploration.ipynb
│
├── src/
│   ├── api.py
│   ├── database.py
│   ├── load_data.py
│   ├── analytics.py
│   └── test_analytics.py
│
├── models/
│   ├── xgboost_model.pkl
│   ├── calibration_model.pkl
│   └── model_config.json
│
├── dashboard/
│   └── app.py
│
├── database/
│
├── powerbi/
│   └── Smart_Energy_Prediction_System.pbix
│
├── tests/
│   └── test_api.py
│
├── logs/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
├── requirements.txt
├── requirements-docker.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10
- PostgreSQL
- Git
- Docker Desktop (for containerized deployment)

### 1. Clone the Repository

```bash
git clone https://github.com/Navya2707/Smart-Energy-Prediction-System.git
```

```bash
cd Smart-Energy-Prediction-System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure your own PostgreSQL credentials:

```env
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=smart_energy_db
API_URL=http://127.0.0.1:8000
```

Never commit your actual `.env` file or database credentials.

### 5. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE smart_energy_db;
```

Create the electricity demand table:

```sql
CREATE TABLE electricity_demand (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL UNIQUE,
    country VARCHAR(50) NOT NULL,
    demand_mw NUMERIC(12, 2) NOT NULL,
    is_anomaly BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 6. Run the ETL Pipeline

After the processed dataset is available:

```bash
python -m src.load_data
```

This loads the processed Germany electricity demand records into PostgreSQL.

### 7. Start the FastAPI Backend

Open a terminal in the project root:

```bash
uvicorn src.api:app --reload
```

API documentation:

`http://127.0.0.1:8000/docs`

### 8. Start the Streamlit Dashboard

Open another terminal in the project root and activate the virtual environment.

Run:

```bash
streamlit run dashboard/app.py
```

Dashboard:

`http://localhost:8501`

## Docker Deployment

The project supports containerized deployment using Docker Compose.

### Prerequisites

- Docker Desktop installed and running.
- PostgreSQL running on the host machine.
- A configured `.env` file.

The Docker build uses a Linux-compatible XGBoost wheel stored in the local `wheels/` directory. Since downloaded wheel files are excluded from GitHub, prepare this dependency before building:

```powershell
New-Item -ItemType Directory -Force wheels
```

```powershell
python -m pip download --no-deps --only-binary=:all: --timeout 180 --retries 10 --platform manylinux_2_28_x86_64 --python-version 310 --implementation cp --abi cp310 xgboost==3.2.0 -d wheels
```

Then build and start the services:

```bash
docker compose up --build -d
```

### Available Services

| Service | URL |
|---|---|
| FastAPI | http://localhost:8000 |
| Swagger Documentation | http://localhost:8000/docs |
| Streamlit Dashboard | http://localhost:8501 |

### Useful Docker Commands

Check running containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs
```

Stop containers:

```bash
docker compose down
```

## Testing

The project includes automated API tests using Pytest.

Run:

```bash
python -m pytest tests/test_api.py -v
```

The test suite covers:

- API health check.
- Valid demand prediction.
- Insufficient demand history.
- Zero demand validation.
- Negative demand validation.

The API test suite successfully passed all five tests during development.

## Limitations

- The dataset contains historical observations ending on September 30, 2020.
- Predictions are historical-data-based next-hour forecasts, not live electricity demand forecasts.
- The forecasting model uses current demand and historical lag features.
- The system does not currently provide a full 24-hour-ahead forecast.
- The nominal 90% uncertainty interval achieved 84.64% observed coverage on the test dataset.
- Anomaly detection identifies potentially unusual patterns, not necessarily confirmed errors.
- Cross-region performance may vary because electricity consumption patterns differ between countries.
- The original raw dataset must be downloaded separately.

## Future Enhancements

- Integrate updated electricity demand datasets.
- Develop multi-step forecasting capabilities.
- Improve uncertainty calibration across different seasons.
- Evaluate additional forecasting algorithms.
- Extend cross-region evaluation to more countries.
- Introduce automated data-quality monitoring.
- Implement scheduled ETL execution.
- Deploy the application to a cloud platform.
- Add real-time monitoring and alerting capabilities.
## Power BI Dashboard

The project includes a three-page Power BI report covering electricity demand trends, model performance, cross-region evaluation, and data quality.

### 1. Energy Demand Overview
![Energy Demand Overview](screenshots/powerbi_overview.png)

### 2. Model Performance
![Model Performance](screenshots/powerbi_model_performance.png)

### 3. Cross-Region & Data Quality
![Cross-Region and Data Quality](screenshots/powerbi_cross_region.png)

Power BI report: `powerbi/Smart_Energy_Prediction_System.pbix`

## Author

**Navya Sree Naidu**

B.Tech – Computer Science and Engineering (AI & ML)

GitHub: https://github.com/Navya2707

## Repository

https://github.com/Navya2707/Smart-Energy-Prediction-System

---

*Smart Energy Prediction System — Combining Machine Learning, Data Engineering, SQL Analytics, and Business Intelligence for reliable electricity demand forecasting.*
