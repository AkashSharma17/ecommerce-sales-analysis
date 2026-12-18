"""
Main pipeline orchestrator for the Ecommerce Sales Analysis Pipeline.
Runs the full workflow: load, clean, export cleaned data, engineer features,
analyze, visualize, export processed data, and run SQL analytics.
"""

from pathlib import Path
import sys

# main.py lives at the project root: <project_root>/main.py
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE_PATH = PROJECT_ROOT / "data" / "raw" / "raw_data.csv"

root_str = str(PROJECT_ROOT)
if root_str not in sys.path:
    sys.path.insert(0, root_str)

from src.logger import LoggerSetup, get_logger  # noqa: E402
from src.loader import Loader  # noqa: E402
from src.data_cleaner import DataCleaner  # noqa: E402
from src.exporter import DataExporter  # noqa: E402
from src.feature_engineering import FeatureEngineer  # noqa: E402
from src.data_analyzer import DataAnalyzer  # noqa: E402
from src.visualizer import DataVisualizer  # noqa: E402
from src.sql_runner import SQLRunner  # noqa: E402

logger = get_logger(__name__)


def run_pipeline(data_path: Path | str = DATA_FILE_PATH) -> None:
    """Execute the full ecommerce sales analysis pipeline end to end."""
    LoggerSetup.setup_logger()
    logger.info("Starting Ecommerce Sales Analysis Pipeline...")

    try:
        # 1. Load raw data
        loader = Loader(Path(data_path))
        df = loader.load_data()

        if df is None or df.empty:
            logger.error("Pipeline stopped: DataFrame is empty or could not be loaded.")
            print("\n[ERROR] Data could not be loaded. Check the logs for details.")
            sys.exit(1)

        # 2. Clean data
        cleaner = DataCleaner()
        cleaner.dataset_info(df)
        df = cleaner.remove_duplicates(df)
        df = cleaner.fix_data_types(df)
        df = cleaner.handle_missing_values(df)
        df = cleaner.handle_anomalies(df)

        # 3. Export cleaned dataset before feature engineering
        exporter = DataExporter()
        exporter.export_cleaned_data(df)

        # 4. Engineer features
        feature_engineer = FeatureEngineer()
        df = feature_engineer.feature_engineering(df)

        # 5. Compute and print business KPIs
        analyzer = DataAnalyzer(df)
        print("\n=== BUSINESS METRICS & KPIs ===")
        print(f"Total Revenue: {analyzer.total_revenue()}")
        print("\nTop Selling Products:\n", analyzer.top_selling_product())
        print("\nMost Profitable Region:\n", analyzer.profitable_region())
        print("\nMonthly Sales Trend:\n", analyzer.monthly_sales_trend())
        print("\nTotal Quantity Sold by Product:\n", analyzer.sold_quantity_by_product())
        print("\nHighest Revenue Generating Product:\n", analyzer.highest_revenue_by_product())
        print("\nTotal Orders by Region:\n", analyzer.total_orders_by_region())

        # 6. Generate visualizations
        logger.info("Generating visualizations...")
        visualizer = DataVisualizer()
        visualizer.top_product(df)
        visualizer.monthly_sales_trend(df)
        visualizer.sales_by_region(df)
        visualizer.distribution_histogram(df)

        # 7. Export processed dataset
        exporter.export_processed_data(df)

        # 8. Load processed data into SQLite and execute SQL queries
        logger.info("Running SQL pipeline...")
        sql_runner = SQLRunner(
            db_path=PROJECT_ROOT / "data" / "sql_outputs" / "ecommerce_sales.db",
            schema_path=PROJECT_ROOT / "sql" / "01_schema_and_setup.sql",
            queries_path=PROJECT_ROOT / "sql" / "02_business_queries.sql",
            output_dir=PROJECT_ROOT / "data" / "sql_outputs",
        )
        exported_sql = sql_runner.run(
            PROJECT_ROOT / "data" / "processed" / "processed_sales_data.csv"
        )
        print(f"\n=== SQL PIPELINE COMPLETED ({len(exported_sql)} queries exported) ===")

        logger.info("Pipeline execution completed successfully!")

    except Exception as exc:
        logger.error("Pipeline crashed due to an error: %s", exc, exc_info=True)
        print(f"\n[ERROR] Pipeline failed: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    run_pipeline()
