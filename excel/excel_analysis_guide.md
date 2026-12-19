# Excel Analysis Guide — Sales Analytics Dashboard

This guide turns `data/processed/sales_data_clean.csv` into an interactive Excel
dashboard. No plugins are required — only built-in features (Tables, PivotTables,
PivotCharts, Slicers, and standard formulas).

---

## 1. Import the Data

1. Open a blank workbook in Excel (2016+ / Microsoft 365).
2. Go to **Data > Get Data > From File > From Text/CSV**.
3. Select `data/processed/sales_data_clean.csv`.
4. In the preview dialog, click **Transform Data** (Power Query opens).
5. Verify column data types:
   - `order_date`, `ship_date` → **Date**
   - `quantity`, `unit_price`, `unit_cost`, `discount`, `sales`, `profit`,
     `profit_margin`, `order_year`, `order_month` → **Whole Number / Decimal**
   - All others → **Text**
6. Click **Close & Load To… > Table** into a new worksheet. Rename the sheet **Data**.

> Alternative: copy-paste the CSV contents and press `Ctrl+T` to convert the
> range into an Excel Table named `Sales`.

---

## 2. Key Formulas (Excel Table named `Sales`)

Structured references make these formulas robust as data grows:

| Purpose | Formula |
|---|---|
| Revenue for one category | `=SUMIFS(Sales[sales], Sales[category], "Electronics")` |
| Revenue for a region + year | `=SUMIFS(Sales[sales], Sales[region], "West", Sales[order_year], 2025)` |
| Number of orders (region) | `=COUNTIFS(Sales[region], "East")` |
| Average order value (segment) | `=AVERAGEIFS(Sales[sales], Sales[segment], "Corporate")` |
| Profit margin % | `=SUM(Sales[profit]) / SUM(Sales[sales])` |
| Revenue of a specific product | `=XLOOKUP("TechPro Ultrabook 14", Sales[product_name], Sales[sales], 0)` |
| Top revenue value | `=MAX(Sales[sales])` |
| Orders in a month | `=COUNTIFS(Sales[month_name], "Dec", Sales[order_year], 2025)` |

Format currency cells with `Ctrl+Shift+$`.

---

## 3. PivotTable 1 — Revenue by Month (Trend)

1. Select any cell in the table → **Insert > PivotTable > New Worksheet**.
2. Rows: `order_year`, then `month_name` (ensure chronological order — sort by
   `order_month` if needed, or group dates by Months instead of using `month_name`).
3. Values: **Sum of `sales`** (rename to "Revenue").
4. **PivotTable Analyze > Insert Line Chart** for the trend.

## 4. PivotTable 2 — Category & Region Performance

1. Rows: `category`, `region` (category outer).
2. Values: Sum of `sales`, Sum of `profit`.
3. Add **Value Field Settings > Show Values As > % of Grand Total** on a second
   copy of `sales` to get revenue share.
4. Insert a **Clustered Column PivotChart**.

## 5. PivotTable 3 — Top 10 Products

1. Rows: `product_name`.
2. Values: Sum of `sales`.
3. Sort descending by revenue, then use
   **Row Labels dropdown > Value Filters > Top 10**.

## 6. PivotTable 4 — Discount Impact

1. Rows: `discount` (group into bands: right-click a value > **Group**,
   interval `0.1`).
2. Values: Sum of `sales`, Sum of `profit`.
3. Compare margin across bands to see where discounts erode profit.

---

## 7. Build the Dashboard Sheet

Create a new sheet named **Dashboard**:

1. **KPI cards (row 1–3):** use `GETPIVOTDATA` or direct formulas in merged
   cells:
   - Total Revenue: `=SUM(Sales[sales])`
   - Total Profit: `=SUM(Sales[profit])`
   - Margin %: `=SUM(Sales[profit])/SUM(Sales[sales])`
   - Orders: `=COUNTA(Sales[order_id])`
2. **Charts:** cut/paste the PivotCharts onto the Dashboard:
   - Line chart — monthly revenue trend
   - Column chart — revenue by category
   - Bar chart — top 10 products
   - Pie chart — revenue by customer segment
3. **Slicers:** select a PivotChart → **PivotTable Analyze > Insert Slicer** —
   add `order_year`, `region`, `segment`, `category`.
4. **Connect slicers to all PivotTables:** right-click each slicer >
   **Report Connections…** > tick every PivotTable.
5. **Polish:**
   - Conditional formatting → Data Bars on the Top-10 table.
   - Gridlines off: **View > uncheck Gridlines**.
   - Consistent color theme: **Page Layout > Colors**.

---

## 8. Refresh Workflow

When the underlying CSV is regenerated:

1. **Data > Refresh All** (`Ctrl+Alt+F5`) updates every PivotTable and chart.
2. If row counts change dramatically, adjust the PivotTable data source:
   **PivotTable Analyze > Change Data Source**.

---

## Checklist

- [ ] Data imported as a Table with correct types
- [ ] 4 PivotTables built (trend, category/region, top products, discounts)
- [ ] 4+ charts placed on Dashboard sheet
- [ ] KPI cards added
- [ ] Slicers connected to all PivotTables
- [ ] Refresh All tested
