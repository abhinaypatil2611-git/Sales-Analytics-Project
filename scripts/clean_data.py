"""Clean the raw sales dataset and produce an analysis-ready table.

Pipeline:
  1. Trim whitespace and standardize text casing
  2. Parse dates (mixed ISO / DD-MM-YYYY formats), coerce invalid values
  3. Impute missing regions (from state) and customer names (from customer_id)
  4. Drop rows missing critical fields or with non-positive quantities
  5. Remove duplicates (exact rows, then repeated order IDs)
  6. Recompute sales, profit, margin; add year/month/quarter dimensions

Input : data/raw/sales_data_raw.csv
Output: data/processed/sales_data_clean.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "sales_data_raw.csv"
OUT_PATH = ROOT / "data" / "processed" / "sales_data_clean.csv"

TEXT_COLS = [
    "ship_mode", "customer_name", "segment", "region", "state", "city",
    "category", "sub_category", "product_name",
]
TITLE_COLS = [
    "ship_mode", "customer_name", "segment", "region", "city",
    "category", "sub_category",
]
NUM_COLS = ["quantity", "unit_price", "unit_cost", "discount", "sales"]
CRITICAL = ["order_id", "order_date", "product_id", "quantity", "unit_price"]

FINAL_COLS = [
    "order_id", "order_date", "ship_date", "ship_mode", "customer_id",
    "customer_name", "segment", "region", "state", "city", "category",
    "sub_category", "product_id", "product_name", "quantity", "unit_price",
    "unit_cost", "discount", "sales", "profit", "profit_margin",
    "order_year", "order_month", "month_name", "quarter",
]


def parse_date(col: pd.Series) -> pd.Series:
    """Parse a date column containing both ISO (YYYY-MM-DD) and
    day-first (DD/MM/YYYY) values. pandas' format='mixed' misapplies
    dayfirst, so each pattern is parsed explicitly."""
    s = col.astype("string").str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    iso = s.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False)
    out[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d", errors="coerce")
    slash = s.notna() & ~iso
    out[slash] = pd.to_datetime(s[slash], format="%d/%m/%Y", errors="coerce")
    return out


def clean() -> tuple[pd.DataFrame, dict]:
    report: dict = {}
    df = pd.read_csv(RAW_PATH)
    report["raw_rows"] = len(df)

    # 1. Whitespace + casing
    for col in TEXT_COLS:
        s = df[col].astype("string").str.strip()
        df[col] = s.mask(s == "", pd.NA)
    for col in TITLE_COLS:
        df[col] = df[col].str.title()
    df["state"] = df["state"].str.upper()

    # 2. Dates + numerics
    df["order_date"] = parse_date(df["order_date"])
    df["ship_date"] = parse_date(df["ship_date"])
    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    report["unparseable_dates"] = int(df["order_date"].isna().sum())

    # 3. Impute missing region via state -> most common region mapping
    state_region = (
        df.loc[df["region"].notna() & df["state"].notna()]
        .groupby("state")["region"]
        .agg(lambda s: s.mode().iat[0])
    )
    missing_region = df["region"].isna()
    df.loc[missing_region, "region"] = df.loc[missing_region, "state"].map(state_region)
    df["region"] = df["region"].fillna("Unknown")
    report["regions_imputed"] = int(missing_region.sum())

    # Impute missing customer names via customer_id
    cust_map = df.loc[df["customer_name"].notna()].groupby("customer_id")["customer_name"].first()
    missing_name = df["customer_name"].isna()
    df.loc[missing_name, "customer_name"] = df.loc[missing_name, "customer_id"].map(cust_map)
    df["customer_name"] = df["customer_name"].fillna("Unknown Customer")
    report["names_imputed"] = int(missing_name.sum())

    # 4. Drop unusable rows
    before = len(df)
    df = df.dropna(subset=CRITICAL)
    report["dropped_missing_critical"] = before - len(df)

    before = len(df)
    df = df[df["quantity"] > 0]
    report["dropped_invalid_quantity"] = before - len(df)

    # 5. Duplicates: exact rows first, then repeated order IDs
    #    (order_id is unique per row in this dataset)
    before = len(df)
    df = df.drop_duplicates()
    report["dropped_exact_duplicates"] = before - len(df)
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    report["dropped_duplicate_order_ids"] = before - len(df)

    # 6. Recompute measures + time dimensions
    df["discount"] = df["discount"].fillna(0).clip(0, 0.9)
    df["sales"] = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2)
    df["profit"] = (df["sales"] - df["quantity"] * df["unit_cost"]).round(2)
    df["profit_margin"] = (df["profit"] / df["sales"]).round(4)

    df["order_year"] = df["order_date"].dt.year.astype(int)
    df["order_month"] = df["order_date"].dt.month.astype(int)
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["quarter"] = "Q" + df["order_date"].dt.quarter.astype(str)

    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)
    df = df[FINAL_COLS]
    report["clean_rows"] = len(df)
    return df, report


def main() -> None:
    df, report = clean()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)

    print("=" * 62)
    print("DATA CLEANING REPORT")
    print("=" * 62)
    print(f"Raw rows loaded              : {report['raw_rows']:>8,}")
    print(f"Clean rows saved             : {report['clean_rows']:>8,}")
    print(f"Rows dropped (missing fields): {report['dropped_missing_critical']:>8}")
    print(f"Rows dropped (invalid qty)   : {report['dropped_invalid_quantity']:>8}")
    print(f"Exact duplicates removed     : {report['dropped_exact_duplicates']:>8}")
    print(f"Duplicate order IDs removed  : {report['dropped_duplicate_order_ids']:>8}")
    print(f"Regions imputed from state   : {report['regions_imputed']:>8}")
    print(f"Customer names imputed       : {report['names_imputed']:>8}")
    print(f"Unparseable dates            : {report['unparseable_dates']:>8}")
    print(f"Date range                   : {df['order_date'].min():%Y-%m-%d} to {df['order_date'].max():%Y-%m-%d}")
    print(f"Output                       : {OUT_PATH}")


if __name__ == "__main__":
    main()
