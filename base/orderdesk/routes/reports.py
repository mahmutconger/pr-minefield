from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import require_role
from ..db import get_db
from ..models import User
from ..money import Currency, MoneyFormatter
from ..repository import tenant_orders

router = APIRouter(prefix="/reports")


@router.get("/orders")
def orders_report(
    user: User = Depends(require_role("manager")), db: Session = Depends(get_db)
):
    return [
        {
            "id": order.id,
            "total_cents": order.total_cents,
        }
        for order in tenant_orders(db, user)
    ]


@router.get("/revenue/{currency}")
def revenue(
    currency: Currency,
    user: User = Depends(require_role("manager")),
    db: Session = Depends(get_db),
):
    total = sum(order.total_cents for order in tenant_orders(db, user))
    return {"revenue": MoneyFormatter(currency).format(total)}
