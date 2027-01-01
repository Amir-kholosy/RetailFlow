"""Print an aggregate Markdown report. No input records are modified or exported."""
import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEYS = {
    "orders": "order_id",
    "customers": "customer_id",
    "products": "product_id",
    "sellers": "seller_id",
    "order_items": "order_id order_item_id",
    "order_payments": "order_id payment_sequential",
    "order_reviews": "review_id order_id",
    "translation": "product_category_name",
    "geolocation": None,
}


def filename(name):
    if name == "translation":
        return "product_category_name_translation.csv"
    return f"olist_{name}_dataset.csv"


def summarize(folder):
    missing = [filename(n) for n in KEYS if not (folder / filename(n)).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing from {folder}: {', '.join(missing)}")
    tables = {}
    print("# Olist source profile\n")
    print("[Olist v2, CC BY-NC-SA 4.0 and method](source-model.md) · [KPI definitions](metrics.md)\n")
    print("Blank means an empty CSV field. Duplicate counts exclude the first occurrence.")
    print("All fields are read as text to preserve leading zeros.\n")
    print("| File | Rows | Columns | Tested key | Rows missing key | Duplicate keys | Exact duplicate rows |")
    print("| --- | ---: | ---: | --- | ---: | ---: | ---: |")
    for name, key in KEYS.items():
        df = pd.read_csv(folder / filename(name), encoding="utf-8-sig", dtype=str,
                         keep_default_na=False, on_bad_lines="error")
        tables[name] = df
        if key:
            cols = key.split()
            blanks = f"{df[cols].eq('').any(axis=1).sum():,}"
            repeats = f"{df.duplicated(cols).sum():,}"
        else:
            blanks = repeats = "n/a"
        print(f"| {filename(name)} | {len(df):,} | {len(df.columns)} | "
              f"{key or 'No declared key'} | {blanks} | {repeats} | {df.duplicated().sum():,} |")

    print("\n## Fields and blank counts\n")
    for name, df in tables.items():
        fields = [f"`{col}` ({count:,})" for col, count in df.eq("").sum().items()]
        print(f"- **{name}** " + ", ".join(fields))

    print("\n## Relationship checks\n")
    print("Counts are child rows. Blank keys are separate from unmatched values. "
          "Postal prefixes test coverage only.\n")
    print("| Child field | Parent field | Blank | Unmatched |")
    print("| --- | --- | ---: | ---: |")
    links = [
        ("orders", "customers", "customer_id"),
        ("order_items", "orders", "order_id"),
        ("order_payments", "orders", "order_id"),
        ("order_reviews", "orders", "order_id"),
        ("order_items", "products", "product_id"),
        ("order_items", "sellers", "seller_id"),
        ("products", "translation", "product_category_name"),
        ("customers", "geolocation", "customer_zip_code_prefix"),
        ("sellers", "geolocation", "seller_zip_code_prefix"),
    ]
    for child, parent, col in links:
        target = "geolocation_zip_code_prefix" if parent == "geolocation" else col
        values = tables[child][col]
        bad = values.ne("") & ~values.isin(tables[parent][target])
        print(f"| {child}.{col} | {parent}.{target} | {values.eq('').sum():,} | {bad.sum():,} |")

    orders = tables["orders"].set_index("order_id")
    print("\n## Order coverage\n")
    print("| Child | Orders with no row | Orders with multiple rows | Maximum rows per order |")
    print("| --- | ---: | ---: | ---: |")
    counts = {}
    for name in ["order_items", "order_payments", "order_reviews"]:
        n = tables[name].order_id.value_counts().reindex(orders.index, fill_value=0)
        counts[name] = n
        print(f"| {name} | {n.eq(0).sum():,} | {n.gt(1).sum():,} | {n.max():,} |")

    buyers = tables["customers"].set_index("customer_id").customer_unique_id
    delivered = orders.loc[orders.order_status == "delivered"]
    who = delivered.customer_id.map(buyers).value_counts()
    actual = pd.to_datetime(delivered.order_delivered_customer_date, errors="coerce")
    due = pd.to_datetime(delivered.order_estimated_delivery_date, errors="coerce")
    eligible = actual.notna() & due.notna()
    late = actual.dt.normalize() > due.dt.normalize()
    payments = tables["order_payments"]
    cents = (pd.to_numeric(payments.payment_value) * 100).round().astype("int64")
    per_order = cents.groupby(payments.order_id).sum().reindex(orders.index, fill_value=0)
    item_count = counts["order_items"]
    extra = (per_order * (item_count - 1).clip(lower=0)).sum()
    dates = orders.order_purchase_timestamp
    print("\n## Findings\n")
    print(f"- Purchases span {dates.min()[:10]} through {dates.max()[:10]}.")
    print(f"- {orders.customer_id.nunique():,} distinct order customer keys map to "
          f"{buyers.nunique():,} distinct buyer IDs.")
    print(f"- {who.ge(2).sum():,} of {len(who):,} buyers with delivered orders had at least two.")
    print(f"- {late.sum():,} of {eligible.sum():,} dated deliveries were late. "
          f"{(~eligible).sum():,} delivered orders lack a usable date pair.")
    print(f"- {tables['order_reviews'].review_id.duplicated().sum():,} repeated review IDs beyond the first occurrence.")
    print(f"- {tables['geolocation'].geolocation_zip_code_prefix.nunique():,} distinct postal prefixes.")
    print(f"- {((item_count > 1) & (counts['order_payments'] > 1)).sum():,} orders have both multiple items and multiple payments.")
    print(f"- Recorded payments across all statuses total BRL {per_order.sum()/100:,.2f}. "
          f"Joining payments to every item with a left join would overstate that by BRL {extra/100:,.2f}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=ROOT / "data/raw/olist")
    summarize(parser.parse_args().folder)
