"""TRANSFORM: clean the raw data and shape it into fact and dimension tables."""
import pandas as pd


def clean_customers(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["customer_id"] = df["customer_id"].astype(int)
    df["city"] = df["city"].str.strip().str.title()
    return df


def clean_products(raw: pd.DataFrame) -> pd.DataFrame:
    return raw.astype({"product_id": int, "unit_price": float})


def parse_dates(text: pd.Series) -> pd.Series:
    """Handle both YYYY-MM-DD and DD/MM/YYYY. Anything else becomes empty."""
    iso = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
    day_first = pd.to_datetime(text, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(day_first)


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (good rows, rejected rows with a reason)."""
    df = raw.drop_duplicates(subset="order_id").copy()
    for col in ("order_id", "customer_id", "product_id", "quantity"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["order_date"] = parse_dates(df["order_date"])

    df["reject_reason"] = ""
    df.loc[df["order_date"].isna(), "reject_reason"] = "bad date"
    df.loc[~(df["quantity"] > 0), "reject_reason"] = "bad quantity"
    df.loc[df["customer_id"].isna(), "reject_reason"] = "missing customer"

    is_good = df["reject_reason"] == ""
    good = df[is_good].drop(columns="reject_reason")
    good = good.astype({"customer_id": int, "product_id": int, "quantity": int})
    return good, df[~is_good]


def transform(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    customers = clean_customers(raw["customers"])
    products = clean_products(raw["products"])
    orders, rejected = clean_orders(raw["orders"])

    sales = orders.merge(products[["product_id", "unit_price"]], on="product_id", how="left")
    sales["amount"] = sales["quantity"] * sales["unit_price"]
    sales["order_date"] = sales["order_date"].dt.strftime("%Y-%m-%d")
    sales = sales.sort_values("order_id")

    return {
        "dim_customer": customers,
        "dim_product": products,
        "fact_sales": sales[["order_id", "customer_id", "product_id",
                             "order_date", "quantity", "amount"]],
        "rejected_orders": rejected,
    }
