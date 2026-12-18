"""Data loading module for the Ecommerce Sales Analysis Pipeline."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


class Loader:
    """Loads raw sales data from a CSV file into a DataFrame."""

    def __init__(self, file_path: str | Path) -> None:
        self.filepath: Path = Path(file_path)
        self.log: logging.Logger = logger

    def load_data(self) -> Optional[pd.DataFrame]:
        """Load and return the CSV dataset, or None if loading fails."""
        try:
            self.log.info("Loading dataset from %s", self.filepath)

            if not self.filepath.is_file():
                self.log.error("Dataset file not found: %s", self.filepath)
                return None

            df = pd.read_csv(self.filepath)
            if df.empty:
                self.log.warning("Dataset is empty: %s", self.filepath)
                return None

            self.log.info("Dataset loaded successfully with shape %s", df.shape)
            return df

        except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
            self.log.error("Invalid or corrupt CSV '%s': %s", self.filepath, exc)
            return None
        except Exception as exc:
            self.log.exception("Unexpected error loading '%s': %s", self.filepath, exc)
            return None
