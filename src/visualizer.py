"""
Visualization module for the Ecommerce Sales Analysis Pipeline.
Generates and saves charts summarizing sales performance.
"""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.logger import get_logger

logger = get_logger(__name__)


class DataVisualizer:
    """Creates and saves visualizations from the processed sales dataset."""

    def __init__(self) -> None:
        self.root_path: Path = Path(__file__).resolve().parents[1]
        self.output_dir: Path = self.root_path / "visualization"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log: logging.Logger = logger

    def _has_columns(self, df: pd.DataFrame, *columns: str) -> bool:
        if df.empty:
            self.log.warning("Dataset is empty. Visualization skipped.")
            return False

        missing = [col for col in columns if col not in df.columns]
        if missing:
            self.log.warning(
                "Missing required columns for chart: %s",
                ", ".join(missing),
            )
            return False
        return True

    def top_product(self, df: pd.DataFrame, top_n: int = 10) -> None:
        """Plot and save a bar chart of the top best-selling products."""
        self.log.info("Generating top %d selling products chart...", top_n)
        if not self._has_columns(df, "Product", "Quantity"):
            return

        top_products = (
            df.groupby("Product", dropna=False)["Quantity"]
            .sum()
            .nlargest(top_n)
        )

        plt.figure(figsize=(10, 6))
        ax = sns.barplot(
            x=top_products.values,
            y=top_products.index,
            hue=top_products.index,
            palette="viridis",
            legend=False,
        )
        for bar, val in zip(ax.patches, top_products.values):
            w = bar.get_width()
            if w > 0:
                ax.text(w + 0.5, bar.get_y() + bar.get_height() / 2, f"{val:g}", va="center", fontsize=9)

        plt.title(f"Top {top_n} Selling Products", fontsize=14, fontweight="bold", pad=12)
        plt.xlabel("Total Quantity Sold", fontsize=11)
        plt.ylabel("Product Name", fontsize=11)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        plt.tight_layout()

        save_path = self.output_dir / "top_products.png"
        plt.savefig(save_path, dpi=200)
        plt.close()
        self.log.info("Top %d selling products chart saved at: %s", top_n, save_path)

    def monthly_sales_trend(self, df: pd.DataFrame) -> None:
        """Plot and save a line chart of monthly sales trends."""
        self.log.info("Generating monthly sales trend chart...")
        if not self._has_columns(df, "Order_Date", "Quantity"):
            return

        order_dates = pd.to_datetime(df["Order_Date"], errors="coerce")
        valid_mask = order_dates.notna()
        if not valid_mask.any():
            self.log.warning("No valid 'Order_Date' values found. Monthly trend skipped.")
            return

        periods = order_dates[valid_mask].dt.to_period("M")
        monthly_sales = (
            df.loc[valid_mask]
            .groupby(periods)["Quantity"]
            .sum()
            .sort_index()
        )
        x_labels = monthly_sales.index.astype(str)
        x_positions = list(range(len(x_labels)))

        plt.figure(figsize=(10, 6))
        plt.plot(
            x_positions,
            monthly_sales.values,
            marker="o",
            markersize=8,
            markerfacecolor="#2c5f8a",
            markeredgecolor="white",
            markeredgewidth=1.5,
            color="#3d7ab5",
            linewidth=2.5,
        )
        plt.fill_between(x_positions, monthly_sales.values, alpha=0.15, color="#3d7ab5")

        for x, y in zip(x_positions, monthly_sales.values):
            plt.text(x, y + 1, f"{y:g}", ha="center", va="bottom", fontsize=9, fontweight="bold")

        plt.title("Monthly Sales Trend", fontsize=14, fontweight="bold", pad=15)
        plt.xlabel("Month", fontsize=11)
        plt.ylabel("Total Quantity Sold", fontsize=11)
        plt.xticks(x_positions, x_labels, rotation=0, fontsize=10)
        plt.yticks(fontsize=10)

        ax = plt.gca()
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()

        save_path = self.output_dir / "monthly_sales_trend.png"
        plt.savefig(save_path, dpi=200)
        plt.close()
        self.log.info("Monthly sales trend chart saved at: %s", save_path)

    def sales_by_region(self, df: pd.DataFrame) -> None:
        """Plot and save a donut chart of sales distribution by region."""
        self.log.info("Generating sales by region chart...")
        if not self._has_columns(df, "Customer_Region", "Quantity"):
            return

        region_sales = (
            df.groupby("Customer_Region", dropna=False)["Quantity"]
            .sum()
            .sort_values(ascending=False)
        )
        colors = sns.color_palette("viridis", len(region_sales))

        plt.figure(figsize=(8, 8))
        _, _, autotexts = plt.pie(
            region_sales.values,
            labels=region_sales.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=colors,
            wedgeprops={"width": 0.45, "edgecolor": "white", "linewidth": 2},
            textprops={"fontsize": 11},
            pctdistance=0.8,
        )
        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontweight("bold")
            autotext.set_fontsize(10)

        plt.title("Sales Distribution by Region", fontsize=14, fontweight="bold", pad=15)
        plt.axis("equal")

        save_path = self.output_dir / "sales_by_region.png"
        plt.savefig(save_path, dpi=200)
        plt.close()
        self.log.info("Sales by region chart saved at: %s", save_path)

    def distribution_histogram(self, df: pd.DataFrame) -> None:
        """Plot and save a histogram of order quantity distribution."""
        self.log.info("Generating quantity distribution histogram...")
        if not self._has_columns(df, "Quantity"):
            return

        plt.figure(figsize=(10, 6))
        sns.histplot(
            df["Quantity"],
            kde=True,
            bins=15,
            color="#3d7ab5",
            edgecolor="white",
            linewidth=0.8,
        )
        plt.title("Quantity Distribution", fontsize=14, fontweight="bold", pad=15)
        plt.xlabel("Quantity", fontsize=11)
        plt.ylabel("Frequency", fontsize=11)

        ax = plt.gca()
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()

        save_path = self.output_dir / "quantity_distribution.png"
        plt.savefig(save_path, dpi=200)
        plt.close()
        self.log.info("Distribution histogram saved at: %s", save_path)
