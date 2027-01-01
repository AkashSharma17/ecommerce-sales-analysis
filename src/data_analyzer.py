"""
Data analysis module for the Ecommerce Sales Analysis Pipeline.
Computes key business metrics from the processed sales dataset.
"""

from __future__ import annotations

import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


class DataAnalyzer:
    """Performs statistical and business analysis on the sales dataset."""

    def __init__(self, df: pd.DataFrame) -> None:
        self.df: pd.DataFrame = df
        logger.info("DataAnalyzer initialized with dataset shape %s.", self.df.shape)

    def _has_columns(self, *columns: str) -> bool:
        """Check whether all required columns exist in the dataset."""
        missing = [col for col in columns if col not in self.df.columns]
        if missing:
            logger.warning("Missing required columns: %s", ", ".join(missing))
            return False
        return True

    def total_revenue(self) -> float:
        """Calculate total revenue across all orders."""
        if self.df.empty:
            return 0.0
        if "Total_Sales" in self.df.columns:
            return float(self.df["Total_Sales"].sum())
        if self._has_columns("Quantity", "Price_Per_Unit"):
            return float((self.df["Quantity"] * self.df["Price_Per_Unit"]).sum())
        return 0.0

    def top_selling_product(self, top_n: int = 5) -> pd.Series:
        """Return the top N products by total quantity sold."""
        if self.df.empty or not self._has_columns("Product", "Quantity"):
            return pd.Series(dtype="float64")
        return self.df.groupby("Product", dropna=False)["Quantity"].sum().nlargest(top_n)

    def profitable_region(self) -> pd.Series:
        """Return total revenue (Total_Sales) per customer region."""
        if self.df.empty or not self._has_columns("Customer_Region", "Total_Sales"):
            return pd.Series(dtype="float64")
        return (
            self.df.groupby("Customer_Region", dropna=False)["Total_Sales"]
            .sum()
            .sort_values(ascending=False)
        )

    def monthly_sales_trend(self) -> pd.Series:
        """Return total revenue (Total_Sales) per month."""
        if self.df.empty or not self._has_columns("Order_Date", "Total_Sales"):
            return pd.Series(dtype="float64")

        order_dates = pd.to_datetime(self.df["Order_Date"], errors="coerce")
        valid_mask = order_dates.notna()
        if not valid_mask.any():
            logger.warning("No valid 'Order_Date' values found for monthly sales trend.")
            return pd.Series(dtype="float64")

        periods = order_dates[valid_mask].dt.to_period("M")
        return (
            self.df.loc[valid_mask]
            .groupby(periods)["Total_Sales"]
            .sum()
            .sort_index()
        )

    def sold_quantity_by_product(self) -> pd.Series:
        """Return total quantity sold per product."""
        if self.df.empty or not self._has_columns("Product", "Quantity"):
            return pd.Series(dtype="float64")
        return (
            self.df.groupby("Product", dropna=False)["Quantity"]
            .sum()
            .sort_values(ascending=False)
        )

    def highest_revenue_by_product(self) -> pd.Series:
        """Return the single product generating the highest total revenue."""
        if self.df.empty or not self._has_columns("Product", "Total_Sales"):
            return pd.Series(dtype="float64")
        return self.df.groupby("Product", dropna=False)["Total_Sales"].sum().nlargest(1)

    def total_orders_by_region(self) -> pd.Series:
        """Return the total number of orders per customer region."""
        if self.df.empty or not self._has_columns("Customer_Region", "Order_ID"):
            return pd.Series(dtype="int64")
        return (
            self.df.groupby("Customer_Region", dropna=False)["Order_ID"]
            .count()
            .sort_values(ascending=False)
        )
