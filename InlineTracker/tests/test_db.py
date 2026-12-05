import pytest
import db


@pytest.fixture
def conn():
    c = db.connect(":memory:")      # throwaway database, gone after the test
    yield c
    c.close()


def test_add_and_list(conn):
    db.addExpenses(conn, 450, "Uber to airport", "Transport")
    rows = db.listExpenses(conn)
    assert len(rows) == 1
    assert rows[0]["description"] == "Uber to airport"
    assert rows[0]["category"] == "Transport"


def test_list_is_newest_first(conn):
    db.addExpenses(conn, 1, "first")
    db.addExpenses(conn, 2, "second")
    assert db.listExpenses(conn)[0]["description"] == "second"


def test_labeled_examples_skips_unlabeled(conn):
    db.addExpenses(conn, 10, "has label", "Food")
    db.addExpenses(conn, 20, "no label")
    assert db.labeled_examples(conn) == [("has label", "Food")]


def test_set_category_changes_only_one_row(conn):
    db.addExpenses(conn, 10, "a", "Food")
    db.addExpenses(conn, 20, "b", "Food")
    assert db.set_category(conn, 1, "Bills") == 1
    cats = {r["description"]: r["category"] for r in db.listExpenses(conn)}
    assert cats == {"a": "Bills", "b": "Food"}


def test_set_category_missing_id_returns_zero(conn):
    assert db.set_category(conn, 999, "Food") == 0


def test_category_totals(conn):
    db.addExpenses(conn, 80, "x", "Food")
    db.addExpenses(conn, 60, "y", "Food")
    db.addExpenses(conn, 120, "z", "Transport")
    db.addExpenses(conn, 5, "w")
    totals = {r["cat"]: r["total"] for r in db.category_totals(conn)}
    assert totals == {"Food": 140, "Transport": 120, "Uncategorised": 5}