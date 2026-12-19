# Sales Analytics Dashboard

An end-to-end sales analytics project: generate a realistic raw dataset, clean
it with Python, analyze it with Python and SQL, and present the results in
Excel and Power BI.

The pipeline runs in two minutes and produces a cleaned dataset, a KPI report,
aggregate tables, and ready-to-use charts — everything a dashboard needs.

---

## Project Structure

```
Sales-Analytics-Project/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                        # sales_data_raw.csv  (generated, messy)
│   └── processed/                  # sales_data_clean.csv (analysis-ready)
│                                   # sales_data.db        (SQLite, from run_sql.py)
├── scripts/
│   ├── generate_dataset.py         # Step 1: create 1,250+ raw sales records
│   ├── clean_data.py               # Step 2: clean and standardize the data
│   ├── analyze_data.py             # Step 3: KPIs, rankings, charts
│   └── run_sql.py                  # Utility: load CSV -> SQLite, run SQL file
├── sql/
│   └── analysis_queries.sql        # 15 analysis queries (SQLite dialect)
├── excel/
│   └── excel_analysis_guide.md     # Step-by-step Excel dashboard guide
├── powerbi/
│   └── powerbi_dashboard_guide.md  # Step-by-step Power BI dashboard guide
└── outputs/
    ├── analysis_summary.txt        # Formatted KPI / ranking report
    ├── *.csv                       # Aggregate tables (monthly, category, ...)
    └── charts/*.png                # Trend and breakdown charts
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the raw dataset (1,250+ records)
python scripts/generate_dataset.py

# 3. Clean it -> data/processed/sales_data_clean.csv
python scripts/clean_data.py

# 4. Analyze -> outputs/ (summary, CSV tables, PNG charts)
python scripts/analyze_data.py

# 5. (Optional) Verify the SQL queries against SQLite
python scripts/run_sql.py
```

Run the commands from the project root. Scripts use paths relative to the
project folder, so they work from any working directory.

---

## The Dataset

1,250 synthetic sales records (2024–2025) for a multi-category retail business.
Every row is one order line:

| Column | Description |
|---|---|
| `order_id` | Unique order identifier (`ORD-2024-00001`) |
| `order_date` / `ship_date` | Order and shipping dates |
| `ship_mode` | Standard / Second / First Class / Same Day |
| `customer_id` / `customer_name` | 180 unique customers |
| `segment` | Consumer, Corporate, Home Office |
| `region`, `state`, `city` | East / West / North / South regions |
| `category`, `sub_category`, `product_id`, `product_name` | 5 categories, 29 products |
| `quantity`, `unit_price`, `unit_cost`, `discount` | Transaction details |
| `sales`, `profit`, `profit_margin` | Computed in the cleaning step |
| `order_year`, `order_month`, `month_name`, `quarter` | Time dimensions |

### Deliberate data-quality issues

The generator injects realistic messiness so the cleaning step is meaningful:
duplicate rows, blank customer names and regions, inconsistent casing, stray
whitespace, mixed date formats (ISO + `DD/MM/YYYY`), zero/negative quantities,
and missing unit prices. `clean_data.py` fixes or removes all of them and
prints a full cleaning report.

---

## Python Scripts

| Script | Purpose |
|---|---|
| `scripts/generate_dataset.py` | Creates the raw CSV with injected quality issues |
| `scripts/clean_data.py` | Cleaning pipeline + imputation + derived columns, prints a report |
| `scripts/analyze_data.py` | KPIs, yearly/category/region/segment tables, top products and customers, discount-band analysis, 5 charts |
| `scripts/run_sql.py` | Loads the cleaned CSV into SQLite and executes every query in `sql/analysis_queries.sql` |

---

## SQL Analysis

`sql/analysis_queries.sql` contains 15 queries covering: executive KPIs,
monthly trend, category and regional performance, a region x category pivot,
top products/customers, margin by sub-category, YoY growth (LAG), running
totals, discount-band profitability, repeat customers, best product per region
(ROW_NUMBER), and average shipping time.

The file is written in the SQLite dialect and is tested automatically by
`scripts/run_sql.py`, which builds `data/processed/sales_data.db` from the
cleaned CSV. Adaptation notes for MySQL and SQL Server are included in the
file header.

---

## Excel Analysis

Follow `excel/excel_analysis_guide.md` to:

1. Import the cleaned CSV as an Excel Table (Power Query).
2. Build 4 PivotTables: monthly trend, category/region, top 10 products,
   discount impact.
3. Add SUMIFS/AVERAGEIFS/XLOOKUP formulas for ad-hoc questions.
4. Assemble a one-page dashboard with KPI cards, PivotCharts, and slicers.

## Power BI Dashboard

Follow `powerbi/powerbi_dashboard_guide.md` to:

1. Load the cleaned CSV and set data types in Power Query.
2. Create a proper date table and star-schema relationship.
3. Write core DAX measures (Revenue, Profit, Margin %, AOV, YoY growth).
4. Build three report pages: Executive Overview, Products & Customers,
   Regional Deep-Dive.

---

## Outputs

After running the pipeline, `outputs/` contains:

- `analysis_summary.txt` — formatted report of all KPIs and rankings
- `yearly_summary.csv`, `monthly_revenue.csv`, `category_summary.csv`,
  `region_summary.csv`, `segment_summary.csv`, `top_products.csv`,
  `top_customers.csv`, `discount_bands.csv`
- `charts/` — `monthly_revenue_trend.png`, `revenue_by_category.png`,
  `revenue_profit_by_region.png`, `top10_products.png`,
  `revenue_by_segment.png`

---

## Tech Stack

- **Python 3.10+** — pandas, numpy, matplotlib, openpyxl
- **SQLite** — for testing the SQL analysis (built automatically)
- **Excel / Power BI Desktop** — for the presentation layer

---

## Notes

- The dataset is fully synthetic and contains no personal data.
- Do not publish or share this repository without the owner's permission.
