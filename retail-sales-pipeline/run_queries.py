"""Run every query in sql/analysis.sql and print the results."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent


def main():
    db = BASE / "warehouse.db"
    if not db.exists():
        raise SystemExit("warehouse.db not found. Run: python run_pipeline.py")
    queries = (BASE / "sql" / "analysis.sql").read_text(encoding="utf-8").split(";")
    with closing(sqlite3.connect(db)) as conn:
        for query in queries:
            if query.strip():
                title = query.strip().splitlines()[0].lstrip("- ")
                print(f"\n{title}\n{'-' * len(title)}")
                print(pd.read_sql_query(query, conn).to_string(index=False))


if __name__ == "__main__":
    main()
