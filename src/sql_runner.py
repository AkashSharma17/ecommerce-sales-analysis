from pathlib import Path
import sqlite3
from typing import Dict, List
import pandas as pd

from src.logger import get_logger

logger = get_logger(__name__)


class SQLRunner:
    """Loads processed sales data into SQLite and executes analytical SQL queries."""

    def __init__(
        self,
        db_path: Path,
        schema_path: Path,
        queries_path: Path,
        output_dir: Path,
        table_name: str = "processed_sales",
    ) -> None:
        self.db_path = Path(db_path)
        self.schema_path = Path(schema_path)
        self.queries_path = Path(queries_path)
        self.output_dir = Path(output_dir)
        self.table_name = table_name

    def _split_sql_statements(self, sql_text: str) -> List[str]:
        statements: List[str] = []
        for raw_stmt in sql_text.split(";"):
            non_comment_lines = [
                line for line in raw_stmt.splitlines()
                if line.strip() and not line.strip().startswith("--")
            ]
            cleaned = "\n".join(non_comment_lines).strip()
            if cleaned:
                statements.append(cleaned)
        return statements

    def run(self, processed_csv_path: Path) -> Dict[str, Path]:
        processed_csv_path = Path(processed_csv_path)
        if not processed_csv_path.exists():
            raise FileNotFoundError(f"Processed CSV not found: {processed_csv_path}")

        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info("Initializing SQLite database at: %s", self.db_path)
        conn = sqlite3.connect(self.db_path)
        exported_files: Dict[str, Path] = {}

        try:
            if self.schema_path.exists():
                schema_sql = self.schema_path.read_text(encoding="utf-8")
                conn.executescript(schema_sql)
                logger.info("Executed SQL schema from: %s", self.schema_path)
            else:
                logger.warning("Schema file not found, skipping: %s", self.schema_path)

            df = pd.read_csv(processed_csv_path)
            df.to_sql(self.table_name, conn, if_exists="replace", index=False)
            conn.commit()
            logger.info(
                "Loaded %d rows into SQLite table '%s'.", len(df), self.table_name
            )

            if not self.queries_path.exists():
                logger.warning("Queries file not found, skipping: %s", self.queries_path)
                return exported_files

            queries_sql = self.queries_path.read_text(encoding="utf-8")
            queries = self._split_sql_statements(queries_sql)
            logger.info("Found %d SQL queries to execute.", len(queries))

            for idx, query in enumerate(queries, start=1):
                result_df = pd.read_sql_query(query, conn)
                out_file = self.output_dir / f"sql_query_{idx:02d}.csv"
                result_df.to_csv(out_file, index=False)
                exported_files[f"query_{idx:02d}"] = out_file
                logger.info(
                    "Query %02d exported (%d rows) -> %s",
                    idx,
                    len(result_df),
                    out_file,
                )

            return exported_files
        except Exception:
            logger.exception("SQL pipeline execution failed.")
            raise
        finally:
            conn.close()
