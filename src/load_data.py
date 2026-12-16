import pandas as pd
import logging

from pathlib import Path
from sqlalchemy import text

from src.database import engine


# -----------------------------------------
# PROJECT PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "germany_demand_with_anomaly_flags.csv"
)

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "etl_pipeline.log"


# -----------------------------------------
# LOGGING CONFIGURATION
# -----------------------------------------

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger(__name__)


# -----------------------------------------
# 1. EXTRACT DATA
# -----------------------------------------

def extract_data():

    logger.info("Starting data extraction.")

    try:
        df = pd.read_csv(FILE_PATH)

        logger.info(
            "Data extraction successful. Records: %d",
            len(df)
        )

        return df

    except Exception:
        logger.exception("Data extraction failed.")
        raise


# -----------------------------------------
# 2. TRANSFORM AND VALIDATE DATA
# -----------------------------------------

def transform_data(df):

    logger.info("Starting data transformation.")

    try:
        df = df.rename(columns={
            "utc_timestamp": "timestamp",
            "DE_load_actual_entsoe_transparency": "demand_mw"
        })

        required_columns = [
            "timestamp",
            "demand_mw",
            "is_anomaly"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            utc=True,
            errors="coerce"
        )

        df["demand_mw"] = pd.to_numeric(
            df["demand_mw"],
            errors="coerce"
        )

        if df["timestamp"].isna().any():
            raise ValueError("Invalid or missing timestamps found.")

        if df["demand_mw"].isna().any():
            raise ValueError("Missing or invalid demand values found.")

        if (df["demand_mw"] <= 0).any():
            raise ValueError("Non-positive demand values found.")

        if df["timestamp"].duplicated().any():
            raise ValueError("Duplicate timestamps found.")

        df["country"] = "Germany"

        df["is_anomaly"] = df["is_anomaly"].astype(bool)

        df = df[[
            "timestamp",
            "country",
            "demand_mw",
            "is_anomaly"
        ]]

        logger.info(
            "Data validation successful. Processed records: %d",
            len(df)
        )

        return df

    except Exception:
        logger.exception("Data transformation or validation failed.")
        raise


# -----------------------------------------
# 3. LOAD DATA INTO POSTGRESQL
# -----------------------------------------

def load_data(df):

    logger.info("Starting PostgreSQL data loading.")

    try:
        with engine.begin() as connection:

            existing_count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM electricity_demand
                    WHERE country = 'Germany'
                """)
            ).scalar()

            if existing_count > 0:
                raise RuntimeError(
                    f"Germany already has {existing_count} records. "
                    "Loading stopped to prevent duplicates."
                )

            df.to_sql(
                name="electricity_demand",
                con=connection,
                if_exists="append",
                index=False,
                method="multi",
                chunksize=1000
            )

        logger.info(
            "PostgreSQL loading successful. Records loaded: %d",
            len(df)
        )

    except Exception:
        logger.exception("PostgreSQL data loading failed.")
        raise


# -----------------------------------------
# 4. MAIN ETL PIPELINE
# -----------------------------------------

def run_pipeline():

    logger.info("========== ETL PIPELINE STARTED ==========")

    try:
        raw_data = extract_data()

        processed_data = transform_data(raw_data)

        load_data(processed_data)

        logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY.")

    except Exception:
        logger.exception("ETL PIPELINE FAILED.")
        raise


if __name__ == "__main__":

    run_pipeline()