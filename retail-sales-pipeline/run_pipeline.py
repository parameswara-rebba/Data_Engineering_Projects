"""Run the whole pipeline: extract -> transform -> check -> load."""
from pathlib import Path

from pipeline.extract import extract
from pipeline.load import load
from pipeline.quality import check
from pipeline.transform import transform

BASE = Path(__file__).parent


def main():
    print("1. Extract")
    raw = extract(BASE / "data" / "raw")
    for name, df in raw.items():
        print(f"  read {name}: {len(df)} rows")

    print("2. Transform")
    tables = transform(raw)
    rejected = tables["rejected_orders"]
    processed = BASE / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(processed / "rejected_orders.csv", index=False)
    print(f"  kept {len(tables['fact_sales'])} orders, rejected {len(rejected)}")

    print("3. Quality checks")
    check(tables)

    print("4. Load")
    load(tables, BASE / "warehouse.db", BASE / "sql" / "schema.sql")
    print("Done. Now run: python run_queries.py")


if __name__ == "__main__":
    main()
