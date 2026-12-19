"""Analyze the cleaned sales dataset: KPIs, trends, rankings, and charts.

Input : data/processed/sales_data_clean.csv
Output: outputs/analysis_summary.txt
        outputs/*.csv (aggregate tables)
        outputs/charts/*.png
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "processed" / "sales_data_clean.csv"
OUT_DIR = ROOT / "outputs"
CHART_DIR = OUT_DIR / "charts"

ACCENT = "#4C72B0"
ORANGE = "#DD8452"
GREEN = "#55A868"
PURPLE = "#8172B3"
PIE_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3"]


def money(v: float) -> str:
    return f"${v:,.2f}"


def table(headers: list[str], rows: list[list], widths: list[int]) -> str:
    out = ["  ".join(h.rjust(w) for h, w in zip(headers, widths))]
    out.append("  ".join("-" * w for w in widths))
    for row in rows:
        out.append("  ".join(str(c).rjust(w) for c, w in zip(row, widths)))
    return "\n".join(out)


def main() -> None:
    df = pd.read_csv(CLEAN_PATH, parse_dates=["order_date", "ship_date"])
    df["ym"] = df["order_date"].dt.to_period("M").astype(str)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("=" * 64)
    lines.append("SALES ANALYSIS SUMMARY")
    lines.append("=" * 64)
    lines.append(f"Generated : {date.today():%Y-%m-%d}")
    lines.append(f"Rows      : {len(df):,}")
    lines.append(f"Period    : {df['ym'].min()} to {df['ym'].max()}")

    # ---- 1. KPIs -----------------------------------------------------------
    revenue = df["sales"].sum()
    profit = df["profit"].sum()
    kpi_lines = [
        "",
        "-" * 64,
        "1. KEY PERFORMANCE INDICATORS",
        "-" * 64,
        f"Total revenue      : {money(revenue)}",
        f"Total profit       : {money(profit)}",
        f"Profit margin      : {profit / revenue * 100:.1f}%",
        f"Total orders       : {len(df):,}",
        f"Average order value: {money(revenue / len(df))}",
        f"Units sold         : {df['quantity'].sum():,.0f}",
        f"Unique customers   : {df['customer_id'].nunique():,}",
    ]
    lines += kpi_lines

    # ---- 2. Yearly performance --------------------------------------------
    yearly = (
        df.groupby("order_year")
        .agg(orders=("order_id", "count"), revenue=("sales", "sum"), profit=("profit", "sum"))
        .reset_index()
    )
    yearly.to_csv(OUT_DIR / "yearly_summary.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "2. YEARLY PERFORMANCE",
        "-" * 64,
        table(
            ["Year", "Orders", "Revenue", "Profit", "Margin %"],
            [[int(r.order_year), f"{r.orders:,}", money(r.revenue), money(r.profit),
              f"{r.profit / r.revenue * 100:.1f}"] for r in yearly.itertuples()],
            [6, 8, 16, 14, 9],
        ),
    ]

    # ---- 3. Monthly trend --------------------------------------------------
    monthly = df.groupby("ym", as_index=False)["sales"].sum().rename(columns={"sales": "revenue"})
    monthly.to_csv(OUT_DIR / "monthly_revenue.csv", index=False)
    best = monthly.loc[monthly["revenue"].idxmax()]
    worst = monthly.loc[monthly["revenue"].idxmin()]
    lines += [
        "",
        "-" * 64,
        "3. MONTHLY REVENUE TREND",
        "-" * 64,
        f"Best  month : {best['ym']}  ({money(best['revenue'])})",
        f"Worst month : {worst['ym']}  ({money(worst['revenue'])})",
        "Chart       : outputs/charts/monthly_revenue_trend.png",
    ]

    # ---- 4. Category performance ------------------------------------------
    cat = (
        df.groupby("category")
        .agg(orders=("order_id", "count"), units=("quantity", "sum"),
             revenue=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )
    cat.to_csv(OUT_DIR / "category_summary.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "4. CATEGORY PERFORMANCE",
        "-" * 64,
        table(
            ["Category", "Orders", "Revenue", "Profit", "Margin %"],
            [[r.category, f"{r.orders:,}", money(r.revenue), money(r.profit),
              f"{r.profit / r.revenue * 100:.1f}"] for r in cat.itertuples()],
            [18, 8, 16, 14, 9],
        ),
        "Chart       : outputs/charts/revenue_by_category.png",
    ]

    # ---- 5. Regional performance ------------------------------------------
    reg = (
        df.groupby("region")
        .agg(orders=("order_id", "count"), revenue=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )
    reg.to_csv(OUT_DIR / "region_summary.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "5. REGIONAL PERFORMANCE",
        "-" * 64,
        table(
            ["Region", "Orders", "Revenue", "Profit", "Margin %"],
            [[r.region, f"{r.orders:,}", money(r.revenue), money(r.profit),
              f"{r.profit / r.revenue * 100:.1f}"] for r in reg.itertuples()],
            [8, 8, 16, 14, 9],
        ),
        "Chart       : outputs/charts/revenue_profit_by_region.png",
    ]

    # ---- 6. Segment performance -------------------------------------------
    seg = (
        df.groupby("segment")
        .agg(orders=("order_id", "count"), revenue=("sales", "sum"), profit=("profit", "sum"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )
    seg.to_csv(OUT_DIR / "segment_summary.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "6. CUSTOMER SEGMENT PERFORMANCE",
        "-" * 64,
        table(
            ["Segment", "Orders", "Revenue", "Share %"],
            [[r.segment, f"{r.orders:,}", money(r.revenue), f"{r.revenue / revenue * 100:.1f}"]
             for r in seg.itertuples()],
            [14, 8, 16, 8],
        ),
        "Chart       : outputs/charts/revenue_by_segment.png",
    ]

    # ---- 7. Top products ---------------------------------------------------
    top_products = (
        df.groupby("product_name")
        .agg(units=("quantity", "sum"), revenue=("sales", "sum"), profit=("profit", "sum"))
        .nlargest(10, "revenue")
        .reset_index()
    )
    top_products.to_csv(OUT_DIR / "top_products.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "7. TOP 10 PRODUCTS BY REVENUE",
        "-" * 64,
        table(
            ["Product", "Units", "Revenue", "Profit"],
            [[r.product_name, f"{r.units:,}", money(r.revenue), money(r.profit)]
             for r in top_products.itertuples()],
            [32, 7, 14, 12],
        ),
        "Chart       : outputs/charts/top10_products.png",
    ]

    # ---- 8. Top customers --------------------------------------------------
    top_customers = (
        df.groupby(["customer_id", "customer_name"])
        .agg(orders=("order_id", "count"), revenue=("sales", "sum"))
        .nlargest(10, "revenue")
        .reset_index()
    )
    top_customers.to_csv(OUT_DIR / "top_customers.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "8. TOP 10 CUSTOMERS BY REVENUE",
        "-" * 64,
        table(
            ["Customer", "Orders", "Lifetime Revenue"],
            [[f"{r.customer_name} ({r.customer_id})", f"{r.orders:,}", money(r.revenue)]
             for r in top_customers.itertuples()],
            [30, 8, 18],
        ),
    ]

    # ---- 9. Discount impact ------------------------------------------------
    df["discount_band"] = pd.cut(
        df["discount"],
        bins=[-0.001, 0.0001, 0.10, 0.20, 0.30, 1.0],
        labels=["0%", "1-10%", "11-20%", "21-30%", "Over 30%"],
    )
    bands = (
        df.groupby("discount_band", observed=True)
        .agg(orders=("order_id", "count"), revenue=("sales", "sum"), profit=("profit", "sum"))
        .reset_index()
    )
    bands.to_csv(OUT_DIR / "discount_bands.csv", index=False)
    lines += [
        "",
        "-" * 64,
        "9. DISCOUNT IMPACT ON PROFITABILITY",
        "-" * 64,
        table(
            ["Discount Band", "Orders", "Revenue", "Margin %"],
            [[str(r.discount_band), f"{r.orders:,}", money(r.revenue),
              f"{r.profit / r.revenue * 100:.1f}"] for r in bands.itertuples()],
            [14, 8, 16, 9],
        ),
    ]
    lines += ["", "=" * 64]

    summary = "\n".join(lines)
    (OUT_DIR / "analysis_summary.txt").write_text(summary + "\n", encoding="utf-8")
    print(summary)
    print(f"Summary saved to : {OUT_DIR / 'analysis_summary.txt'}")

    # ---- Charts ------------------------------------------------------------
    # 1. Monthly revenue trend
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly["ym"], monthly["revenue"], marker="o", color=ACCENT, linewidth=2)
    ax.set_title("Monthly Revenue Trend", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue ($)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "monthly_revenue_trend.png", dpi=150)
    plt.close(fig)

    # 2. Revenue by category
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(cat["category"], cat["revenue"], color=ACCENT)
    ax.bar_label(bars, labels=[f"${v:,.0f}" for v in cat["revenue"]], padding=3, fontsize=9)
    ax.margins(y=0.15)
    ax.set_title("Revenue by Category", fontsize=14, fontweight="bold")
    ax.set_ylabel("Revenue ($)")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "revenue_by_category.png", dpi=150)
    plt.close(fig)

    # 3. Revenue vs profit by region
    fig, ax = plt.subplots(figsize=(9, 5))
    x = range(len(reg))
    w = 0.38
    ax.bar([i - w / 2 for i in x], reg["revenue"], w, label="Revenue", color=ACCENT)
    ax.bar([i + w / 2 for i in x], reg["profit"], w, label="Profit", color=ORANGE)
    ax.set_xticks(list(x))
    ax.set_xticklabels(reg["region"])
    ax.set_title("Revenue vs Profit by Region", fontsize=14, fontweight="bold")
    ax.set_ylabel("Amount ($)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "revenue_profit_by_region.png", dpi=150)
    plt.close(fig)

    # 4. Top 10 products
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(top_products["product_name"], top_products["revenue"], color=GREEN)
    ax.bar_label(bars, labels=[f"${v:,.0f}" for v in top_products["revenue"]], padding=3, fontsize=9)
    ax.invert_yaxis()
    ax.margins(x=0.12)
    ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold")
    ax.set_xlabel("Revenue ($)")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "top10_products.png", dpi=150)
    plt.close(fig)

    # 5. Revenue share by segment
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(
        seg["revenue"],
        labels=seg["segment"],
        autopct="%1.1f%%",
        colors=PIE_COLORS[: len(seg)],
        startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    )
    ax.set_title("Revenue Share by Customer Segment", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "revenue_by_segment.png", dpi=150)
    plt.close(fig)

    print(f"Charts saved to  : {CHART_DIR}")


if __name__ == "__main__":
    main()
