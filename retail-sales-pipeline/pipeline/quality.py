"""QUALITY CHECKS: stop the pipeline before bad data reaches the warehouse."""
import pandas as pd


def check(tables: dict[str, pd.DataFrame]) -> None:
    sales = tables["fact_sales"]
    checks = {
        "fact_sales has rows": len(sales) > 0,
        "order_id is unique": sales["order_id"].is_unique,
        "no empty values": not sales.isna().any().any(),
        "quantity is positive": (sales["quantity"] > 0).all(),
        "every customer exists": sales["customer_id"].isin(tables["dim_customer"]["customer_id"]).all(),
        "every product exists": sales["product_id"].isin(tables["dim_product"]["product_id"]).all(),
        "no future dates": (sales["order_date"] <= pd.Timestamp.today().strftime("%Y-%m-%d")).all(),
    }
    for name, passed in checks.items():
        print(f"  {'PASS' if passed else 'FAIL'}  {name}")
    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        raise ValueError(f"Quality checks failed: {failed}")
