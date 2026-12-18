"""
Data cleaning module for the Ecommerce Sales Analysis Pipeline.
Handles dataset inspection, deduplication, type fixes, missing values,
and anomaly removal.
"""

from __future__ import annotations

import io
import logging

import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


class DataCleaner:
    """Performs cleaning and validation operations on the sales dataset."""

    def __init__(self) -> None:
        self.log: logging.Logger = logger

    def dataset_info(self, df: pd.DataFrame) -> None:
        """Log dataset structure and missing value counts."""
        self.log.info("Extracting dataset summary and missing value counts...")

        buffer = io.StringIO()
        df.info(buf=buffer)
        info_string = buffer.getvalue()

        missing_info = df.isna().sum().to_string()

        self.log.info("\n=== DATASET INFO ===\n%s", info_string)
        self.log.info("\n=== MISSING VALUES ===\n%s", missing_info)

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows from the dataset."""
        df_cleaned = df.copy()
        before = len(df_cleaned)
        df_cleaned = df_cleaned.drop_duplicates()
        after = len(df_cleaned)

        self.log.info(
            "Removed %d duplicate rows. Remaining rows: %d",
            before - after,
            after,
        )
        return df_cleaned

    def fix_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert columns to their appropriate data types."""
        self.log.info("Fixing data types...")
        df_cleaned = df.copy()

        if "Order_Date" in df_cleaned.columns:
            df_cleaned["Order_Date"] = pd.to_datetime(
                df_cleaned["Order_Date"],
                errors="coerce",
            )
            self.log.info("Converted 'Order_Date' to datetime format.")

        return df_cleaned

    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill missing values: median for numeric columns, 'Unknown' for object columns."""
        self.log.info("Handling missing values in numeric and categorical columns...")
        df_cleaned = df.copy()

        numeric_columns = df_cleaned.select_dtypes(include="number").columns
        for col in numeric_columns:
            if df_cleaned[col].isna().any():
                median_val = df_cleaned[col].median()
                df_cleaned[col] = df_cleaned[col].fillna(median_val)
                self.log.info(
                    "Filled missing values in numeric column '%s' with median: %s",
                    col,
                    median_val,
                )

        categorical_columns = df_cleaned.select_dtypes(include=["object", "string"]).columns
        for col in categorical_columns:
            if df_cleaned[col].isna().any():
                df_cleaned[col] = df_cleaned[col].fillna("Unknown")
                self.log.info(
                    "Filled missing values in categorical column '%s' with 'Unknown'",
                    col,
                )

        self.log.info("Missing value handling complete.")
        return df_cleaned

    def handle_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove rows with invalid (zero or negative) quantity or price values."""
        self.log.info("Checking for anomalies (negative or invalid values)...")
        df_cleaned = df.copy()
        before = len(df_cleaned)

        for col in ("Quantity", "Price_Per_Unit"):
            if col in df_cleaned.columns:
                numeric_series = pd.to_numeric(df_cleaned[col], errors="coerce")
                df_cleaned = df_cleaned[numeric_series > 0]

        after = len(df_cleaned)
        self.log.info(
            "Anomaly detection complete. Removed %d invalid rows.",
            before - after,
        )
        return df_cleaned
