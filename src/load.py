import csv
import sys
from datetime import date
from pathlib import Path

import duckdb
from sqlalchemy import create_engine, text


SID = "2026201163"
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "star.duckdb"


def read_csv(name):
    path = ROOT / name
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def scalar_int(conn, sql):
    return int(conn.execute(text(sql)).scalar_one())


def unsafe_branch_search(conn, branch_name):
    sql = f"SELECT * FROM dim_branch WHERE branch_name = '{branch_name}'"
    return conn.execute(text(sql)).fetchall()


def safe_branch_search(conn, branch_name):
    sql = text("SELECT * FROM dim_branch WHERE branch_name = :branch_name")
    return conn.execute(sql, {"branch_name": branch_name}).fetchall()


def main():
    if DB.exists():
        DB.unlink()

    conn = duckdb.connect(str(DB))
    conn.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))

    branches = ["Nəsimi", "Yasamal", "Xətai"]
    conn.executemany(
        "INSERT INTO dim_branch VALUES (?, ?)",
        [(i + 1, name) for i, name in enumerate(branches)],
    )

    items = read_csv(f"onlayn_kurs_items_{SID}.csv")
    conn.executemany(
        "INSERT INTO dim_item VALUES (?, ?, ?, ?, ?)",
        [(i + 1, int(row["item_id"]), row["title"], row["category"], float(row["price"]))
         for i, row in enumerate(items)],
    )

    people = read_csv(f"onlayn_kurs_people_{SID}.csv")
    conn.executemany(
        "INSERT INTO dim_person VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [(i + 1, int(row["person_id"]), row["name"], row["branch"], row["plan"],
          date(2026, 1, 1), None, True)
         for i, row in enumerate(people)],
    )

    conn.execute("""
        INSERT INTO dim_date
        SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER),
               d,
               CAST(strftime(d, '%Y') AS INTEGER),
               CAST(strftime(d, '%m') AS INTEGER),
               CAST(strftime(d, '%d') AS INTEGER)
        FROM range(DATE '2026-01-01', DATE '2026-12-01', INTERVAL 1 DAY) t(d)
    """)

    changes = read_csv(f"onlayn_kurs_changes_{SID}.csv")
    person_versions = {}
    next_key = 801

    for person in people:
        person_versions[int(person["person_id"])] = 1

    latest_daily_change = {}
    for change in sorted(changes, key=lambda row: (int(row["person_id"]), row["changed_at"])):
        latest_daily_change[(int(change["person_id"]), change["changed_at"])] = change

    for change in sorted(
        latest_daily_change.values(),
        key=lambda row: (int(row["person_id"]), row["changed_at"]),
    ):
        person_id = int(change["person_id"])
        changed_at = date.fromisoformat(change["changed_at"])
        current_rows = conn.execute(
            "SELECT person_key, branch, plan, effective_from FROM dim_person "
            "WHERE person_id=? AND is_current=true",
            [person_id],
        ).fetchall()
        if not current_rows:
            continue
        old_key, old_branch, old_plan, old_from = current_rows[0]
        new_branch = change["new_branch"]
        new_plan = change["new_plan"]
        if old_branch == new_branch and old_plan == new_plan:
            continue

        conn.execute(
            "UPDATE dim_person SET effective_to=?, is_current=false WHERE person_key=?",
            [changed_at, old_key],
        )
        new_key = next_key
        next_key += 1
        conn.execute(
            "INSERT INTO dim_person VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [new_key, person_id,
             conn.execute("SELECT name FROM dim_person WHERE person_key=?", [old_key]).fetchone()[0],
             new_branch, new_plan, changed_at, None, True],
        )

    events = read_csv(f"onlayn_kurs_events_{SID}.csv")
    item_price = {
        int(row["item_id"]): float(row["price"])
        for row in items
    }
    item_key = {
        int(row["item_id"]): i + 1
        for i, row in enumerate(items)
    }
    branch_key = {name: i + 1 for i, name in enumerate(branches)}

    fact_rows = []
    for row in events:
        event_id = int(row["event_id"])
        person_id = int(row["person_id"])
        item_id = int(row["item_id"])
        event_date = date.fromisoformat(row["event_date"])
        version = conn.execute(
            "SELECT person_key FROM dim_person "
            "WHERE person_id=? AND effective_from<=? "
            "AND (effective_to IS NULL OR effective_to>?) "
            "ORDER BY effective_from DESC LIMIT 1",
            [person_id, event_date, event_date],
        ).fetchone()
        person_key = version[0] if version else person_id
        branch_key_value = branch_key[row["branch"]]
        date_key = int(event_date.strftime("%Y%m%d"))
        quantity = int(row["quantity"])
        revenue = quantity * item_price[item_id]
        fact_rows.append(
            (event_id, person_key, item_key[item_id], branch_key_value, date_key, quantity, revenue)
        )

    conn.executemany(
        "INSERT INTO fact_event VALUES (?, ?, ?, ?, ?, ?, ?)",
        fact_rows,
    )

    print("TABLE_COUNTS_DIRECT", {
        "dim_date": conn.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0],
        "dim_branch": conn.execute("SELECT COUNT(*) FROM dim_branch").fetchone()[0],
        "dim_item": conn.execute("SELECT COUNT(*) FROM dim_item").fetchone()[0],
        "dim_person": conn.execute("SELECT COUNT(*) FROM dim_person").fetchone()[0],
        "fact_event": conn.execute("SELECT COUNT(*) FROM fact_event").fetchone()[0],
    })
    print("SCD_PERSON_VERSIONS", conn.execute(
        "SELECT person_id, COUNT(*) FROM dim_person GROUP BY person_id "
        "ORDER BY COUNT(*) DESC, person_id LIMIT 10"
    ).fetchall())

    conn.close()

    engine = create_engine(f"duckdb:///{DB}")
    sqlalchemy_conn = engine.connect()
    unsafe_input = "Xətai' OR '1'='1"
    unsafe_result = unsafe_branch_search(sqlalchemy_conn, unsafe_input)
    safe_result = safe_branch_search(sqlalchemy_conn, unsafe_input)
    counts = {
        "dim_date": scalar_int(sqlalchemy_conn, "SELECT COUNT(*) FROM dim_date"),
        "dim_branch": scalar_int(sqlalchemy_conn, "SELECT COUNT(*) FROM dim_branch"),
        "dim_item": scalar_int(sqlalchemy_conn, "SELECT COUNT(*) FROM dim_item"),
        "dim_person": scalar_int(sqlalchemy_conn, "SELECT COUNT(*) FROM dim_person"),
        "fact_event": scalar_int(sqlalchemy_conn, "SELECT COUNT(*) FROM fact_event"),
    }
    print("TABLE_COUNTS_SQLALCHEMY", counts)
    print("UNSAFE_INJECTION_RESULT_COUNT", len(unsafe_result))
    print("SAFE_PARAMETER_RESULT_COUNT", len(safe_result))
    sqlalchemy_conn.close()
    engine.dispose()


if __name__ == "__main__":
    main()
