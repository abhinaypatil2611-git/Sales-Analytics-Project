"""Generate a realistic raw sales dataset (1,250+ records) with intentional
data-quality issues so the cleaning pipeline has real work to do.

Injected issues:
  - exact duplicate rows
  - blank customer names / regions
  - inconsistent text casing and stray whitespace
  - mixed date formats (ISO + DD/MM/YYYY)
  - invalid quantities (0 / negative)
  - a few missing unit prices

Output: data/raw/sales_data_raw.csv
"""

from __future__ import annotations

import calendar
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "sales_data_raw.csv"

SEED = 42
N_ROWS = 1250

FIRST_NAMES = [
    "James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
    "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Charles", "Karen", "Daniel", "Lisa", "Matthew", "Nancy",
    "Anthony", "Betty", "Mark", "Sandra", "Steven", "Ashley", "Andrew", "Emily",
    "Paul", "Donna", "Joshua", "Michelle", "Kenneth", "Carol", "Kevin", "Amanda",
]
LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
]

CITIES = {
    "East": [("New York", "NY"), ("Boston", "MA"), ("Philadelphia", "PA"), ("Newark", "NJ")],
    "West": [("Los Angeles", "CA"), ("Seattle", "WA"), ("San Francisco", "CA"), ("Denver", "CO")],
    "North": [("Chicago", "IL"), ("Detroit", "MI"), ("Minneapolis", "MN"), ("Columbus", "OH")],
    "South": [("Houston", "TX"), ("Miami", "FL"), ("Atlanta", "GA"), ("Dallas", "TX")],
}
REGIONS = ["East", "West", "North", "South"]
REGION_W = [0.30, 0.28, 0.22, 0.20]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_W = [0.50, 0.30, 0.20]

SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_W = [0.60, 0.20, 0.15, 0.05]
SHIP_DAYS = {
    "Standard Class": (4, 7),
    "Second Class": (2, 3),
    "First Class": (1, 2),
    "Same Day": (0, 1),
}

CATEGORY_PREFIX = {
    "Electronics": "ELC",
    "Furniture": "FRN",
    "Office Supplies": "OFF",
    "Apparel": "APP",
    "Groceries": "GRC",
}

# (category, sub_category, product_name, min_price, max_price)
PRODUCTS = [
    ("Electronics", "Laptops", "TechPro Ultrabook 14", 850, 1600),
    ("Electronics", "Laptops", "NovaBook Air 13", 700, 1250),
    ("Electronics", "Laptops", "Vertex Gaming Laptop 15", 1100, 1900),
    ("Electronics", "Monitors", "ClearView 24 LED Monitor", 130, 260),
    ("Electronics", "Monitors", "ClearView 27 IPS Monitor", 220, 420),
    ("Electronics", "Monitors", "UltraWide 34 Curved Display", 480, 850),
    ("Electronics", "Smartphones", "Pulse X5 Smartphone", 450, 950),
    ("Electronics", "Smartphones", "Pulse X5 Pro Smartphone", 700, 1150),
    ("Electronics", "Headphones", "SoundWave Wireless Headphones", 90, 280),
    ("Electronics", "Headphones", "SoundWave Earbuds Pro", 60, 180),
    ("Electronics", "Keyboards", "MechType Mechanical Keyboard", 55, 150),
    ("Furniture", "Chairs", "ErgoComfort Task Chair", 120, 380),
    ("Furniture", "Chairs", "ErgoComfort Executive Chair", 260, 620),
    ("Furniture", "Desks", "OakLine Standing Desk", 380, 890),
    ("Furniture", "Desks", "OakLine Writing Desk", 160, 340),
    ("Furniture", "Bookcases", "OakLine 5-Shelf Bookcase", 110, 260),
    ("Furniture", "Tables", "MetroWare Conference Table", 500, 1200),
    ("Office Supplies", "Paper", "CopyMaster Printer Paper (Case)", 28, 55),
    ("Office Supplies", "Pens", "InkFlow Gel Pen Set", 6, 18),
    ("Office Supplies", "Binders", "BindPro 3-Ring Binder", 5, 16),
    ("Office Supplies", "Staplers", "StapleMax Heavy-Duty Stapler", 12, 34),
    ("Office Supplies", "Storage", "OfficeStax File Organizer", 15, 40),
    ("Apparel", "T-Shirts", "UrbanFit Cotton T-Shirt", 9, 28),
    ("Apparel", "Jackets", "NorthTrail Winter Jacket", 70, 210),
    ("Apparel", "Shoes", "StrideRunner Running Shoes", 55, 160),
    ("Apparel", "Shoes", "StrideRunner Trail Shoes", 65, 180),
    ("Groceries", "Coffee", "BrewPoint Arabica Coffee (2 lb)", 14, 32),
    ("Groceries", "Snacks", "NatureCrunch Granola Bars (Box)", 8, 20),
    ("Groceries", "Beverages", "PureSpring Sparkling Water (24 pk)", 10, 24),
]

PRODUCT_IDS = {
    (cat, sub, name): f"{CATEGORY_PREFIX[cat]}-{sub[:3].upper()}-{i:03d}"
    for i, (cat, sub, name, _, _) in enumerate(PRODUCTS, start=1)
}

# Seasonality: Q4-heavy (Nov/Dec peaks)
MONTH_W = [6.5, 5.5, 7.5, 7.0, 7.0, 8.0, 7.5, 8.0, 9.0, 10.0, 12.0, 12.0]
QTY_W = [22, 20, 16, 12, 9, 7, 5, 4, 3, 2]
DISCOUNTS = [0.0, 0.0, 0.0, 0.0, 0.05, 0.05, 0.10, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
DISCOUNT_W = [16, 16, 14, 12, 8, 8, 8, 6, 5, 4, 2, 1, 0.6, 0.4]

COLUMNS = [
    "order_id", "order_date", "ship_date", "ship_mode", "customer_id",
    "customer_name", "segment", "region", "state", "city", "category",
    "sub_category", "product_id", "product_name", "quantity", "unit_price",
    "unit_cost", "discount", "sales",
]


def build_customers(n: int = 180) -> list[tuple[str, str]]:
    used: set[str] = set()
    customers = []
    for i in range(1, n + 1):
        while True:
            name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            if name not in used:
                used.add(name)
                break
        customers.append((f"CUST-{1000 + i}", name))
    return customers


def random_order_date() -> date:
    year = random.choices([2024, 2025], weights=[48, 52])[0]
    month = random.choices(range(1, 13), weights=MONTH_W)[0]
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, random.randint(1, last_day))


def build_orders() -> pd.DataFrame:
    customers = build_customers()
    rows = []
    for i in range(N_ROWS):
        cust_id, cust_name = random.choice(customers)
        region = random.choices(REGIONS, weights=REGION_W)[0]
        city, state = random.choice(CITIES[region])
        cat, sub, pname, plo, phi = random.choice(PRODUCTS)
        order_date = random_order_date()
        ship_mode = random.choices(SHIP_MODES, weights=SHIP_W)[0]
        lo, hi = SHIP_DAYS[ship_mode]
        ship_date = order_date + timedelta(days=random.randint(lo, hi))
        quantity = random.choices(range(1, 11), weights=QTY_W)[0]
        unit_price = round(random.uniform(plo, phi), 2)
        unit_cost = round(unit_price * random.uniform(0.55, 0.80), 2)
        discount = random.choices(DISCOUNTS, weights=DISCOUNT_W)[0]
        sales = round(quantity * unit_price * (1 - discount), 2)
        rows.append({
            "order_id": f"ORD-{order_date.year}-{i + 1:05d}",
            "order_date": order_date,
            "ship_date": ship_date,
            "ship_mode": ship_mode,
            "customer_id": cust_id,
            "customer_name": cust_name,
            "segment": random.choices(SEGMENTS, weights=SEGMENT_W)[0],
            "region": region,
            "state": state,
            "city": city,
            "category": cat,
            "sub_category": sub,
            "product_id": PRODUCT_IDS[(cat, sub, pname)],
            "product_name": pname,
            "quantity": quantity,
            "unit_price": unit_price,
            "unit_cost": unit_cost,
            "discount": discount,
            "sales": sales,
        })
    return pd.DataFrame(rows, columns=COLUMNS)


def inject_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    idx = list(df.index)

    # Exact duplicate rows (~30)
    df = pd.concat([df, df.sample(n=30, random_state=SEED)], ignore_index=True)
    df = df.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    idx = list(df.index)

    for i in random.sample(idx, 25):
        df.at[i, "customer_name"] = ""
    for i in random.sample(idx, 15):
        df.at[i, "region"] = ""
    for i in random.sample(idx, 30):
        c = df.at[i, "category"]
        df.at[i, "category"] = random.choice([c.upper(), c.lower(), f"  {c.upper()} "])
    for i in random.sample(idx, 40):
        col = random.choice(["customer_name", "product_name"])
        df.at[i, col] = f"  {df.at[i, col]} "
    for i in random.sample(idx, 10):
        df.at[i, "quantity"] = random.choice([0, -1, -2])
    for i in random.sample(idx, 3):
        df.at[i, "unit_price"] = pd.NA
    for i in random.sample(idx, 12):
        d = pd.Timestamp(df.at[i, "order_date"])
        df.at[i, "order_date"] = d.strftime("%d/%m/%Y")
    return df


def main() -> None:
    random.seed(SEED)
    df = inject_quality_issues(build_orders())
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_PATH, index=False)

    print("=" * 62)
    print("RAW SALES DATASET GENERATED")
    print("=" * 62)
    print(f"Rows written        : {len(df):,}")
    print(f"Unique order IDs    : {df['order_id'].nunique():,}")
    print(f"Unique customers    : {df['customer_id'].nunique():,}")
    print(f"Blank customer names: {(df['customer_name'] == '').sum()}")
    print(f"Blank regions       : {(df['region'] == '').sum()}")
    print(f"Non-positive qty    : {(pd.to_numeric(df['quantity'], errors='coerce') <= 0).sum()}")
    print(f"Output              : {RAW_PATH}")


if __name__ == "__main__":
    main()
