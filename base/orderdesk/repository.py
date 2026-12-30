from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from .models import Order, User


def tenant_orders(db: Session, user: User) -> list[Order]:
    """Orders of the caller's tenant, with the customer already loaded."""
    query = (
        select(Order)
        .where(Order.tenant_id == user.tenant_id)
        .options(joinedload(Order.customer))
        .order_by(Order.id)
    )
    return list(db.scalars(query))
