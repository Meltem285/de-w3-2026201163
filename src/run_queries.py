import json
import datetime
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "star.duckdb"
QUERIES = ROOT / "queries"


def first_rows(rows, limit=5):
    converted = []
    for row in rows[:limit]:
        converted.append([
            value.isoformat() if isinstance(value, (datetime.date, datetime.datetime)) else value
            for value in row
        ])
    return converted


def execute_named(conn, name, parameters=None):
    sql = (QUERIES / name).read_text(encoding="utf-8")
    parameters = parameters or {}
    cursor = conn.execute(sql, parameters)
    return cursor.fetchall(), [column[0] for column in cursor.description]


def main():
    conn = duckdb.connect(str(DB), read_only=True)
    results = {}

    rows, cols = execute_named(conn, "a_monthly_branch.sql", {"branch_name": None})
    results["a"] = {"columns": cols, "first_rows": first_rows(rows)}

    rows, cols = execute_named(conn, "b_top3_items.sql")
    results["b"] = {"columns": cols, "first_rows": first_rows(rows)}

    rows, cols = execute_named(conn, "c_monthly_growth.sql", {"branch_name": None})
    results["c"] = {"columns": cols, "first_rows": first_rows(rows)}

    rows, cols = execute_named(conn, "d_unused_items.sql", {"category": None})
    results["d"] = {"columns": cols, "first_rows": first_rows(rows), "count": len(rows)}

    rows, cols = execute_named(conn, "e_scd_comparison.sql")
    results["e"] = {"columns": cols, "first_rows": first_rows(rows)}

    rows, cols = execute_named(conn, "scd_versions.sql")
    results["scd_versions"] = {"columns": cols, "first_rows": first_rows(rows), "count": len(rows)}

    conn.close()

    conn = duckdb.connect(str(DB))
    before = conn.execute(
        "EXPLAIN ANALYZE SELECT i.category, SUM(f.revenue) "
        "FROM fact_event f JOIN dim_item i ON i.item_key=f.item_key "
        "WHERE i.category='A' GROUP BY i.category"
    ).fetchall()
    conn.execute("CREATE INDEX IF NOT EXISTS idx_fact_item ON fact_event(item_key)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_item_category ON dim_item(category)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_fact_date ON fact_event(date_key)")
    after = conn.execute(
        "EXPLAIN ANALYZE SELECT i.category, SUM(f.revenue) "
        "FROM fact_event f JOIN dim_item i ON i.item_key=f.item_key "
        "WHERE i.category='A' GROUP BY i.category"
    ).fetchall()
    results["f"] = {
        "before": "\n".join(str(row[1]) if len(row) > 1 else str(row[0]) for row in before),
        "after": "\n".join(str(row[1]) if len(row) > 1 else str(row[0]) for row in after),
    }
    conn.close()

    (ROOT / "query_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
