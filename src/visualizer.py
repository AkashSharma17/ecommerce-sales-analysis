"""
Visualization module for the Ecommerce Sales Analysis Pipeline.
Generates and saves charts summarizing sales performance.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from src.logger import get_logger

logger = get_logger(__name__)

MAIN_COLOR = "#2c5f8a"
MUTED_COLOR = "#c5d3e0"
TEXT_COLOR = "#1f2933"
SUBTEXT_COLOR = "#6b7280"


def short_number(value: float, _position: int | None = None) -> str:
    """Format a number compactly: 500 -> 0.5K, 30395 -> 30.4K."""
    if abs(value) >= 500:
        return f"{value / 1000:.1f}".removesuffix(".0") + "K"
    return f"{value:,.0f}"


class DataVisualizer:
    """Creates and saves charts from the processed sales dataset."""

    def __init__(self) -> None:
        self.output_dir: Path = Path(__file__).resolve().parents[1] / "visualization"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _has_columns(self, df: pd.DataFrame, *columns: str) -> bool:
        """Check that the dataset has rows and all required columns."""
        if df.empty:
            logger.warning("Dataset is empty. Visualization skipped.")
            return False

        missing = [col for col in columns if col not in df.columns]
        if missing:
            logger.warning("Missing required columns for chart: %s", ", ".join(missing))
            return False
        return True

    @staticmethod
    def _new_chart(title: str, subtitle: str) -> tuple[plt.Figure, plt.Axes]:
        """Create a clean figure with a headline and a supporting line."""
        fig, ax = plt.subplots(figsize=(10, 6), facecolor="white")
        fig.text(0.04, 0.945, title, fontsize=17, fontweight="bold", color=TEXT_COLOR)
        fig.text(0.04, 0.895, subtitle, fontsize=11, color=SUBTEXT_COLOR)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#d1d5db")
        ax.tick_params(length=0, labelsize=10.5, colors=TEXT_COLOR, pad=8)
        return fig, ax

    def _save(self, fig: plt.Figure, filename: str) -> None:
        """Save the figure to the output folder and close it."""
        save_path = self.output_dir / filename
        fig.tight_layout(rect=(0.02, 0, 0.98, 0.87))
        fig.savefig(save_path, dpi=200)
        plt.close(fig)
        logger.info("Chart saved at: %s", save_path)

    def _ranked_bar(
        self,
        values: pd.Series,
        labels: list[str],
        title: str,
        subtitle: str,
        filename: str,
    ) -> None:
        """Draw a horizontal bar chart with the largest value highlighted on top."""
        fig, ax = self._new_chart(title, subtitle)
        colors = [MAIN_COLOR if v == values.max() else MUTED_COLOR for v in values]
        names = [str(name) for name in values.index]
        bars = ax.barh(names, values.values, color=colors, height=0.68)
        ax.bar_label(bars, labels=labels, padding=6, fontsize=10, color=TEXT_COLOR)
        ax.invert_yaxis()
        ax.margins(x=0.16)
        ax.xaxis.set_visible(False)
        ax.spines["bottom"].set_visible(False)
        self._save(fig, filename)

    def top_product(self, df: pd.DataFrame, top_n: int = 10) -> None:
        """Plot the best-selling products by quantity."""
        logger.info("Generating top selling products chart...")
        if not self._has_columns(df, "Product", "Quantity"):
            return

        totals = df.groupby("Product", dropna=False)["Quantity"].sum().nlargest(top_n)
        self._ranked_bar(
            totals,
            labels=[short_number(v) for v in totals],
            title=f"{totals.index[0]} leads in units sold",
            subtitle="Units sold by product",
            filename="top_products.png",
        )

    def monthly_sales_trend(self, df: pd.DataFrame) -> None:
        """Plot total revenue per month."""
        logger.info("Generating monthly revenue trend chart...")
        if not self._has_columns(df, "Order_Date", "Total_Sales"):
            return

        order_dates = pd.to_datetime(df["Order_Date"], errors="coerce")
        valid_mask = order_dates.notna()
        if not valid_mask.any():
            logger.warning("No valid 'Order_Date' values found. Monthly trend skipped.")
            return

        periods = order_dates[valid_mask].dt.to_period("M")
        monthly = df.loc[valid_mask].groupby(periods)["Total_Sales"].sum().sort_index()
        labels = [period.strftime("%b %Y") for period in monthly.index]

        peak = monthly.idxmax().strftime("%B %Y")
        fig, ax = self._new_chart(
            f"Revenue peaked in {peak}",
            f"Monthly revenue, total {short_number(monthly.sum())}",
        )
        positions = list(range(len(monthly)))
        ax.plot(positions, monthly.values, linewidth=3, color=MAIN_COLOR)
        ax.scatter(positions, monthly.values, s=70, color="white",
                   edgecolors=MAIN_COLOR, linewidths=2.5, zorder=3)
        ax.fill_between(positions, monthly.values, alpha=0.08, color=MAIN_COLOR)
        for x, y in zip(positions, monthly.values):
            ax.annotate(short_number(y), (x, y), xytext=(0, 12), textcoords="offset points",
                        ha="center", fontsize=11, fontweight="bold", color=TEXT_COLOR)
        ax.set_xticks(positions, labels)
        ax.margins(x=0.07)
        ax.set_ylim(0, monthly.max() * 1.18)
        ax.yaxis.set_major_formatter(FuncFormatter(short_number))
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        self._save(fig, "monthly_sales_trend.png")

    def sales_by_region(self, df: pd.DataFrame) -> None:
        """Plot revenue and revenue share for each region."""
        logger.info("Generating revenue by region chart...")
        if not self._has_columns(df, "Customer_Region", "Total_Sales"):
            return

        totals = (
            df.groupby("Customer_Region", dropna=False)["Total_Sales"]
            .sum()
            .sort_values(ascending=False)
        )
        shares = totals / totals.sum() * 100
        self._ranked_bar(
            totals,
            labels=[f"{short_number(v)}  ({s:.1f}%)" for v, s in zip(totals, shares)],
            title=f"{totals.index[0]} is the top region by revenue",
            subtitle=f"Revenue and share of total ({short_number(totals.sum())})",
            filename="sales_by_region.png",
        )

    def distribution_histogram(self, df: pd.DataFrame) -> None:
        """Plot how many orders there are for each order quantity."""
        logger.info("Generating order quantity distribution chart...")
        if not self._has_columns(df, "Quantity"):
            return

        counts = df["Quantity"].value_counts().sort_index()

        common = counts.idxmax()
        fig, ax = self._new_chart(
            f"Most orders contain {common:g} unit{'' if common == 1 else 's'}",
            "Number of orders by units per order",
        )
        colors = [MAIN_COLOR if c == counts.max() else MUTED_COLOR for c in counts]
        bars = ax.bar([f"{q:g}" for q in counts.index], counts.values, color=colors, width=0.65)
        ax.bar_label(bars, labels=[short_number(c) for c in counts], padding=4,
                     fontsize=10, color=TEXT_COLOR)
        ax.set_xlabel("Units per order", fontsize=10.5, color=SUBTEXT_COLOR)
        ax.yaxis.set_visible(False)
        self._save(fig, "quantity_distribution.png")