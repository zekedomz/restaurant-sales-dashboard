"""Load the CSVs into SQLite, check them, and run every query."""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent


def connect():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript((ROOT / "sql/schema.sql").read_text())
    for table in ("menu_items", "orders", "order_items", "staffing"):
        with open(ROOT / f"data/{table}.csv", newline="") as f:
            rows = list(csv.reader(f))
        marks = ",".join("?" * len(rows[0]))
        db.executemany(f"INSERT INTO {table} VALUES ({marks})", rows[1:])
    return db


def queries():
    text = (ROOT / "sql/queries.sql").read_text()
    parts = re.split(r"-- name: (\w+)\n", text)[1:]
    return dict(zip(parts[::2], parts[1::2]))


def check(db):
    """Totals must agree whichever way they are added up."""
    total = db.execute("""SELECT SUM(oi.quantity * m.price) FROM order_items oi
                          JOIN menu_items m USING (item_id)""").fetchone()[0]
    monthly = sum(r[2] for r in db.execute(queries()["monthly_sales"]))
    items = sum(r[3] for r in db.execute(queries()["item_performance"]))
    assert abs(total - monthly) < 1 and abs(total - items) < 1, "Totals disagree"
    empty = db.execute("""SELECT COUNT(*) FROM orders WHERE order_id NOT IN
                          (SELECT order_id FROM order_items)""").fetchone()[0]
    assert empty == 0, f"{empty} orders have no items"
    print(f"Checks passed. Total sales: ${total:,.2f}")


if __name__ == "__main__":
    db = connect()
    check(db)
    for name, sql in queries().items():
        cur = db.execute(sql)
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        widths = [max(len(str(x)) for x in [c, *[r[i] for r in rows]]) for i, c in enumerate(cols)]
        print(f"\n== {name} ==")
        for r in [cols, *rows]:
            print("  ".join(str(x).ljust(w) for x, w in zip(r, widths)))
