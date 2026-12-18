from datetime import date

from sqlalchemy.orm import Mapped, mapped_column

from .extensions import db

DEPARTMENTS = ("Custom", "Bowl")


class WorkOrder(db.Model):
    __tablename__ = "work_orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    work_order: Mapped[int] = mapped_column(index=True)
    sales_order: Mapped[int]
    item_id: Mapped[str] = mapped_column(db.String(32), index=True)
    short_description: Mapped[str] = mapped_column(db.String(120))
    customer: Mapped[str] = mapped_column(db.String(120))
    quantity: Mapped[int]
    status: Mapped[str] = mapped_column(db.String(24))
    department: Mapped[str] = mapped_column(db.String(24), index=True)
    start_date: Mapped[date]
    due_date: Mapped[date]


# Column key -> table heading. This is also the whitelist of sortable columns.
COLUMNS = {
    "work_order": "Work Order",
    "sales_order": "Sales Order",
    "item_id": "Item ID",
    "short_description": "Description",
    "customer": "Customer",
    "quantity": "Qty",
    "status": "Status",
    "start_date": "Start Date",
    "due_date": "Due Date",
}
