"""Load the cleaned sales CSV into SQLite and run every query in
sql/analysis_queries.sql to verify the SQL works end to end.

Usage:
    python scripts/run_sql.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "processed" / "sales_data_clean.csv"
DB_PATH = ROOT / "data" / "processed" / "sales_data.db"
SQL_PATH = ROOT / "sql" / "analysis_queries.sql"


def build_database(conn: sqlite3.Connection) -> int:
    df = pd.read_csv(CSV_PATH, parse_dates=["order_date", "ship_date"])
    df.to_sql("sales", conn, if_exists="replace", index=False)
    return len(df)


def extract_statements(sql_text: str) -> list[str]:
    lines = [ln for ln in sql_text.splitlines() if not ln.lstrip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main() -> None:
    if not CSV_PATH.exists():
        raise SystemExit(f"Cleaned data not found: {CSV_PATH}\nRun scripts/clean_data.py first.")

    conn = sqlite3.connect(DB_PATH)
    try:
        rows = build_database(conn)
        print(f"Loaded {rows:,} rows into {DB_PATH} (table: sales)")
        print("=" * 64)

        statements = extract_statements(SQL_PATH.read_text(encoding="utf-8"))
        passed = 0
        for i, stmt in enumerate(statements, start=1):
            try:
                cur = conn.execute(stmt)
                if cur.description is None:
                    print(f"Query {i:2d}: OK (no result set)")
                    continue
                result = cur.fetchall()
                cols = [d[0] for d in cur.description]
                print(f"Query {i:2d}: OK - {len(result):,} row(s) | columns: {', '.join(cols)}")
                for r in result[:3]:
                    print("        ", tuple(r))
                if len(result) > 3:
                    print(f"         ... ({len(result) - 3} more rows)")
                passed += 1
            except sqlite3.Error as exc:
                print(f"Query {i:2d}: FAILED - {exc}")
        print("=" * 64)
        print(f"{passed}/{len(statements)} queries executed successfully.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
