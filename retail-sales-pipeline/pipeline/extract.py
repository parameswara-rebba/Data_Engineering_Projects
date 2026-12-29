"""EXTRACT: read the raw files exactly as they are, without fixing anything."""
from pathlib import Path

import pandas as pd


def extract(raw_dir: Path) -> dict[str, pd.DataFrame]:
    # dtype=str keeps the source text untouched; types are set in transform.
    return {
        name: pd.read_csv(raw_dir / f"{name}.csv", dtype=str)
        for name in ("customers", "products", "orders")
    }
