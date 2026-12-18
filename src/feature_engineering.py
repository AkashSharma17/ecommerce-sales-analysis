"""
Feature engineering module for the Ecommerce Sales Analysis Pipeline.
Derives additional columns used in downstream analysis.
"""

from __future__ import annotations

import logging

import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


class FeatureEngineer:
    """Adds derived columns to the cleaned sales dataset."""

    def __init__(self) -> None:
        self.log: logging.Logger = logger

    def feature_engineering(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create Total_Sales, Month, and Year columns from existing data."""
        self.log.info("Starting feature engineering process...")
        df_feature = df.copy()

        required_cols = {"Quantity", "Price_Per_Unit"}
        if required_cols.issubset(df_feature.columns):
            df_feature["Total_Sales"] = (
                df_feature["Quantity"] * df_feature["Price_Per_Unit"]
            )
            self.log.info("Created 'Total_Sales' column successfully.")
        else:
            missing = sorted(required_cols - set(df_feature.columns))
            self.log.warning(
                "Skipping 'Total_Sales'; missing required columns: %s",
                ", ".join(missing),
            )

        if "Order_Date" in df_feature.columns and pd.api.types.is_datetime64_any_dtype(
            df_feature["Order_Date"]
        ):
            df_feature["Month"] = df_feature["Order_Date"].dt.month
            df_feature["Year"] = df_feature["Order_Date"].dt.year
            self.log.info("Extracted 'Month' and 'Year' from 'Order_Date'.")
        else:
            self.log.warning(
                "'Order_Date' is missing or not in datetime format. Month/Year extraction skipped."
            )

        self.log.info("Feature engineering completed successfully.")
        return df_feature
