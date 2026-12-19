# Power BI Dashboard Guide — Sales Analytics

Build a professional, multi-page Sales Analytics dashboard in Power BI Desktop
using `data/processed/sales_data_clean.csv`.

---

## 1. Get the Data

1. Open **Power BI Desktop**.
2. **Home > Get Data > Text/CSV** → select `data/processed/sales_data_clean.csv`.
3. Click **Transform Data** to open Power Query.
4. In Power Query, confirm data types:
   - `order_date`, `ship_date` → **Date**
   - `quantity`, `order_year`, `order_month` → **Whole Number**
   - `unit_price`, `unit_cost`, `discount`, `sales`, `profit`, `profit_margin` → **Decimal Number**
   - Everything else → **Text**
5. Optional cleanup: remove `month_name` and `quarter` (Power BI can derive
   them from the date), rename the query to **Sales**.
6. **Home > Close & Apply**.

---

## 2. Create a Date Table (recommended)

In **Modeling > New Table**:

```dax
DateTable =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2025, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month Name", FORMAT ( [Date], "MMM" ),
    "Quarter", "Q" & FORMAT ( [Date], "Q" ),
    "Year-Month", FORMAT ( [Date], "YYYY-MM" )
)
```

Then:

1. **Table tools > Mark as date table** → choose `Date`.
2. **Model view:** drag `DateTable[Date]` onto `Sales[order_date]` to create a
   one-to-many relationship.
3. Sort `Month Name` by `Month Number` (select column > **Sort by column**).

---

## 3. DAX Measures

Create these in the **Sales** table (**New Measure**):

```dax
Total Revenue = SUM ( Sales[sales] )

Total Profit = SUM ( Sales[profit] )

Profit Margin % = DIVIDE ( [Total Profit], [Total Revenue] )

Total Orders = COUNTROWS ( Sales )

Units Sold = SUM ( Sales[quantity] )

Avg Order Value = DIVIDE ( [Total Revenue], [Total Orders] )

Revenue YoY % =
VAR PrevYear = CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( DateTable[Date] ) )
RETURN DIVIDE ( [Total Revenue] - PrevYear, PrevYear )

Profit YoY % =
VAR PrevYear = CALCULATE ( [Total Profit], SAMEPERIODLASTYEAR ( DateTable[Date] ) )
RETURN DIVIDE ( [Total Profit] - PrevYear, PrevYear )

Top Product Revenue =
MAXX (
    TOPN ( 1, VALUES ( Sales[product_name] ), [Total Revenue] ),
    [Total Revenue]
)
```

Format measures as currency/percent in the **Measure tools** ribbon.

---

## 4. Report Page 1 — Executive Overview

| Visual | Fields | Notes |
|---|---|---|
| Card (x4) | Total Revenue, Total Profit, Profit Margin %, Total Orders | KPI band across the top |
| Line chart | X: `DateTable[Year-Month]`, Y: `Total Revenue` | Monthly trend |
| Clustered column chart | X: `category`, Y: `Total Revenue`, `Total Profit` | Category comparison |
| Map (or filled map) | Location: `state`, Size: `Total Revenue` | Regional footprint |
| Slicer | `DateTable[Year]` | Page-level filter |

## 5. Report Page 2 — Products & Customers

| Visual | Fields | Notes |
|---|---|---|
| Bar chart (Top N) | Y: `product_name`, X: `Total Revenue` | Visual-level filter: Top 10 by value |
| Table | `customer_name`, Total Orders, Total Revenue | Sort descending |
| Donut chart | Legend: `segment`, Values: `Total Revenue` | Segment mix |
| Column chart | X: `discount` bands or `discount`, Y: `Profit Margin %` | Discount impact |
| Decomposition tree | Analyze: `Total Revenue`, By: `category`, `sub_category`, `region` | Interactive drill-down |

## 6. Report Page 3 — Regional Deep-Dive

| Visual | Fields | Notes |
|---|---|---|
| Matrix | Rows: `region`, `state`; Values: Total Revenue, Total Profit | With conditional formatting (data bars) |
| Treemap | Category: `region`, Values: `Total Revenue` | Share comparison |
| Line chart | X: `DateTable[Year-Month]`, Y: `Total Profit`, Legend: `region` | Profit trend per region |

---

## 7. Interactivity & Polish

1. **Sync slicers:** View > Sync Slicers — keep the year slicer consistent
   across pages.
2. **Drill-through:** right-click the Top Products visual > enable
   drill-through to a detail page filtered by product.
3. **Tooltips:** create a small tooltip page (mini trend chart per product).
4. **Theme:** View > Themes > pick a built-in theme, or import a custom JSON.
5. **Title/header:** add text boxes with the report title and last-refresh note
   (`UPDATETIMESTAMP()` is not available in import mode — mention refresh date
   manually or use a Power Query step).

---

## 8. Publish (optional)

1. **Home > Publish** to push the report to the Power BI Service.
2. Before publishing, confirm your organization's data policy — this dataset is
   synthetic, so there are no privacy concerns, but check with the workspace
   admin anyway.

---

## Checklist

- [ ] CSV imported with correct data types
- [ ] Date table created, marked as date table, related to Sales
- [ ] Core DAX measures created
- [ ] Page 1: KPI cards + trend + category + map
- [ ] Page 2: Top products + customers + segment + discount impact
- [ ] Page 3: regional matrix + treemap + profit trend
- [ ] Slicers synced, drill-through tested
