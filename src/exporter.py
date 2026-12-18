"""
Data export module for the Ecommerce Sales Analysis Pipeline.
Saves the cleaned and processed dataset to disk.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


class DataExporter:
    """Exports cleaned and processed datasets to the project's data directories."""

    def __init__(self) -> None:
        # File path: Ecommerce_project/src/exporter.py -> project root is parents[1]
        self.root_path: Path = Path(__file__).resolve().parents[1]
        self.cleaned_dir: Path = self.root_path / "data" / "cleaned"
        self.processed_dir: Path = self.root_path / "data" / "processed"

        self.cleaned_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)

        self.log: logging.Logger = logger

    def _save_csv(self, df: pd.DataFrame, output_path: Path, label: str) -> None:
        """Validate and write a DataFrame to CSV."""
        if df is None or df.empty:
            self.log.warning("Skipping %s export; DataFrame is empty or None.", label)
            return

        try:
            df.to_csv(output_path, index=False)
            self.log.info("%s exported to: %s", label.capitalize(), output_path)
        except Exception as exc:
            self.log.exception("Failed to export %s to '%s': %s", label, output_path, exc)

    def export_cleaned_data(self, df: pd.DataFrame) -> None:
        """Save the cleaned DataFrame (pre-feature-engineering) to a CSV file."""
        output_path = self.cleaned_dir / "clean_sales_data.csv"
        self._save_csv(df, output_path, "cleaned data")

    def export_processed_data(self, df: pd.DataFrame) -> None:
        """Save the feature-engineered DataFrame to the processed data directory."""
        output_path = self.processed_dir / "processed_sales_data.csv"
        self._save_csv(df, output_path, "processed data")
