"""LOAD: write the clean tables into a SQLite database (our mini warehouse)."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


def load(tables: dict[str, pd.DataFrame], db_path: Path, schema_path: Path) -> None:
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        # The schema drops and recreates tables, so a rerun never doubles the data.
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        for name in ("dim_customer", "dim_product", "fact_sales"):
            tables[name].to_sql(name, conn, if_exists="append", index=False)
            print(f"  loaded {name}: {len(tables[name])} rows")
        conn.commit()
