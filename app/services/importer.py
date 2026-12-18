"""Import work orders from a delimited ERP text export.

This is the modernised descendant of the original ``translateJSON`` script.
Expected columns (header row required): see ``REQUIRED``.
"""
import csv
import re
from datetime import date, datetime

from ..extensions import db
from ..models import WorkOrder

REQUIRED = [
    "work_order", "sales_order", "item_id", "short_description", "customer",
    "quantity", "status", "department", "start_date", "due_date",
]
_NUMBER = re.compile(r"^\d+(\.\d+)?$")


def to_int(value: str) -> int:
    """'12' or '12.0' -> 12. Raises ValueError for anything else."""
    value = value.strip()
    if not _NUMBER.match(value):
        raise ValueError(f"not a number: {value!r}")
    return int(float(value))


def to_date(value: str) -> date:
    """Accepts 2026-01-31, 1/31/2026 and '2026-01-31 00:00:00'."""
    value = value.strip().removesuffix("00:00:00").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unrecognised date: {value!r}")


def import_file(path, delimiter: str = ",") -> int:
    """Load rows from ``path`` into the database. Returns the number imported."""
    count = 0
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        missing = set(REQUIRED) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {sorted(missing)}")
        for row in reader:
            db.session.add(
                WorkOrder(
                    work_order=to_int(row["work_order"]),
                    sales_order=to_int(row["sales_order"]),
                    item_id=row["item_id"].strip(),
                    short_description=row["short_description"].strip(),
                    customer=row["customer"].strip(),
                    quantity=to_int(row["quantity"]),
                    status=row["status"].strip(),
                    department=row["department"].strip().title(),
                    start_date=to_date(row["start_date"]),
                    due_date=to_date(row["due_date"]),
                )
            )
            count += 1
    db.session.commit()
    return count
