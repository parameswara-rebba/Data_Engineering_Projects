import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
import pytest

from pipeline.load import load
from pipeline.quality import check
from pipeline.transform import transform

SCHEMA = Path(__file__).parent.parent / "sql" / "schema.sql"


@pytest.fixture
def raw():
    return {
        "customers": pd.DataFrame({"customer_id": ["1"], "customer_name": ["Asha"], "city": [" DELHI "]}),
        "products": pd.DataFrame({"product_id": ["1"], "product_name": ["Pen"],
                                  "category": ["Stationery"], "unit_price": ["10"]}),
        "orders": pd.DataFrame(
            [["1", "1", "1", "2", "2026-01-05"],
             ["1", "1", "1", "2", "2026-01-05"],   # duplicate
             ["2", "1", "1", "3", "06/01/2026"],   # DD/MM/YYYY
             ["3", None, "1", "1", "2026-01-07"],  # missing customer
             ["4", "1", "1", "-1", "2026-01-08"],  # bad quantity
             ["5", "1", "1", "1", "not a date"]],  # bad date
            columns=["order_id", "customer_id", "product_id", "quantity", "order_date"]),
    }


def test_good_rows_are_cleaned(raw):
    tables = transform(raw)
    sales = tables["fact_sales"]
    assert sales["order_id"].tolist() == [1, 2]
    assert sales["order_date"].tolist() == ["2026-01-05", "2026-01-06"]
    assert sales["amount"].tolist() == [20.0, 30.0]
    assert tables["dim_customer"]["city"].tolist() == ["Delhi"]


def test_bad_rows_are_rejected_with_a_reason(raw):
    reasons = transform(raw)["rejected_orders"]["reject_reason"].tolist()
    assert reasons == ["missing customer", "bad quantity", "bad date"]


def test_quality_check_stops_unknown_customer(raw):
    raw["orders"].loc[0, "customer_id"] = "99"
    with pytest.raises(ValueError, match="every customer exists"):
        check(transform(raw))


def test_running_load_twice_does_not_double_data(raw, tmp_path):
    db = tmp_path / "test.db"
    tables = transform(raw)
    load(tables, db, SCHEMA)
    load(tables, db, SCHEMA)
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0] == 2
