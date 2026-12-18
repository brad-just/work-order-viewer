from datetime import date

import pytest

from app.models import WorkOrder
from app.services.importer import import_file, to_date, to_int
from app.services.orders import list_orders


def test_to_int():
    assert to_int("5") == 5
    assert to_int("3.0") == 3
    with pytest.raises(ValueError):
        to_int("STOCK")
    with pytest.raises(ValueError):
        to_int("")


def test_to_date_formats():
    assert to_date("6/24/19") == date(2019, 6, 24)
    assert to_date("2026-02-01 00:00:00") == date(2026, 2, 1)
    with pytest.raises(ValueError):
        to_date("soon")


def test_list_orders_sorted_and_filtered(app):
    rows = list_orders("Bowl", "quantity", "desc")
    assert rows and all(r.department == "Bowl" for r in rows)
    qtys = [r.quantity for r in rows]
    assert qtys == sorted(qtys, reverse=True)


def test_import_file(app):
    before = WorkOrder.query.count()
    assert import_file("data/sample_export.txt", delimiter=";") == 2
    assert WorkOrder.query.count() == before + 2


def test_import_rejects_missing_columns(app, tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("a,b\n1,2\n")
    with pytest.raises(ValueError, match="missing columns"):
        import_file(bad)


def test_sqlite_file_directory_is_created(tmp_path):
    """Fresh clones have no ./instance folder; create_app must make it."""
    from app import create_app
    from app.config import TestConfig

    class FileConfig(TestConfig):
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{tmp_path / 'missing' / 'dir' / 'wo.sqlite3'}"

    create_app(FileConfig)
    assert (tmp_path / "missing" / "dir" / "wo.sqlite3").exists()
