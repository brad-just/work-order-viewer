"""Querying work orders. Stateless: everything comes from arguments."""
from sqlalchemy import select

from ..extensions import db
from ..models import COLUMNS, WorkOrder


def list_orders(department: str, sort: str = "due_date", direction: str = "asc"):
    """Return orders for a department, sorted by a whitelisted column."""
    if sort not in COLUMNS:
        sort = "due_date"
    column = getattr(WorkOrder, sort)
    column = column.desc() if direction == "desc" else column.asc()
    stmt = (
        select(WorkOrder)
        .where(WorkOrder.department == department)
        .order_by(column, WorkOrder.id)
    )
    return db.session.scalars(stmt).all()
