import os
import sqlite3
from datetime import date
from pathlib import Path


def default_path():
    env = os.environ.get("EXPENSE_DB")
    if env:
        return env
    folder = Path.home() / ".expense-tracker"
    folder.mkdir(exist_ok=True)
    return str(folder / "expenses.db")


def connect(path=None):
    conn = sqlite3.connect(path or default_path())
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            amount      REAL NOT NULL,
            description TEXT NOT NULL,
            category    TEXT
        )
    """)
    return conn


def addExpenses(conn, amount, description, category=None):
    conn.execute(
        "INSERT INTO expenses (date, amount, description, category) VALUES (?, ?, ?, ?)",
        (date.today().isoformat(), amount, description, category),
    )
    conn.commit()


def listExpenses(conn):
    return conn.execute(
        "SELECT * FROM expenses ORDER BY date DESC, id DESC"
    ).fetchall()


def labeled_examples(conn):
    rows = conn.execute(
        "SELECT description, category FROM expenses WHERE category IS NOT NULL"
    ).fetchall()
    return [(r["description"], r["category"]) for r in rows]


def set_category(conn, expense_id, category):
    cur = conn.execute(
        "UPDATE expenses SET category = ? WHERE id = ?",
        (category, expense_id),
    )
    conn.commit()
    return cur.rowcount


def category_totals(conn):
    return conn.execute("""
        SELECT COALESCE(category, 'Uncategorised') AS cat, SUM(amount) AS total
        FROM expenses
        GROUP BY cat
        ORDER BY total DESC
    """).fetchall()