"""Deterministic, entirely fictional sample data."""
import random
from datetime import date, timedelta

from .extensions import db
from .models import DEPARTMENTS, WorkOrder

CUSTOMERS = ["Northwind Kitchens", "Contoso Interiors", "Fabrikam Builders",
             "Tailspin Hospitality", "Adventure Works Supply", "Wingtip Remodeling"]
PRODUCTS = {
    "Custom": [
        "Undermount Sink", "Drop-In Sink", "Farmhouse Sink", "Prep Station", "Backsplash Panel",
    ],
    "Bowl": ["Round Bowl 12in", "Oval Bowl 16in", "Square Bowl 10in", "Bar Bowl", "Trough Bowl"],
}
STATUSES = ["Released", "In Progress", "On Hold", "Ready to Ship"]


def seed(count: int = 60, rng_seed: int = 42, reset: bool = False) -> int:
    """Insert ``count`` fake orders. With ``reset`` existing rows are removed first."""
    if reset:
        db.session.query(WorkOrder).delete()
    elif db.session.query(WorkOrder).count():
        return 0  # already seeded; keep container restarts idempotent
    rng = random.Random(rng_seed)
    base = date(2026, 1, 5)
    for i in range(count):
        dept = DEPARTMENTS[i % len(DEPARTMENTS)]
        start = base + timedelta(days=rng.randint(0, 60))
        db.session.add(
            WorkOrder(
                work_order=100000 + rng.randint(0, 899999),
                sales_order=500000 + rng.randint(0, 499999),
                item_id=f"{rng.randint(100, 499)}-{rng.randint(100, 999)}",
                short_description=rng.choice(PRODUCTS[dept]),
                customer=rng.choice(CUSTOMERS),
                quantity=rng.randint(1, 25),
                status=rng.choice(STATUSES),
                department=dept,
                start_date=start,
                due_date=start + timedelta(days=rng.randint(5, 30)),
            )
        )
    db.session.commit()
    return count
