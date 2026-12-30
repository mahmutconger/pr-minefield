from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import current_user, order_in_tenant, require_role
from ..db import get_db
from ..events import bus
from ..models import Order, OrderItem, User

router = APIRouter(prefix="/orders")


class StatusChange(BaseModel):
    status: str


@router.get("")
def list_orders(user: User = Depends(current_user), db: Session = Depends(get_db)):
    orders = db.scalars(
        select(Order).where(Order.tenant_id == user.tenant_id).order_by(Order.id)
    )
    return [
        {
            "id": order.id,
            "status": order.status,
            "total_cents": order.total_cents,
        }
        for order in orders
    ]


@router.get("/{order_id}")
def get_order(order: Order = Depends(order_in_tenant)):
    return {
        "id": order.id,
        "status": order.status,
        "total_cents": order.total_cents,
    }


@router.get("/{order_id}/items")
def list_items(
    order: Order = Depends(order_in_tenant), db: Session = Depends(get_db)
):
    items = db.scalars(
        select(OrderItem).where(OrderItem.order_id == order.id).order_by(OrderItem.id)
    ).all()
    return [{"id": item.id, "quantity": item.quantity} for item in items]


@router.post("/{order_id}/status", dependencies=[Depends(require_role("clerk"))])
def change_status(
    change: StatusChange,
    order: Order = Depends(order_in_tenant),
    db: Session = Depends(get_db),
):
    order.status = change.status
    db.commit()
    bus.publish("order.updated", {"id": order.id})
    return {"id": order.id, "status": order.status}


@router.post("/{order_id}/refund", dependencies=[Depends(require_role("manager"))])
def refund(order: Order = Depends(order_in_tenant), db: Session = Depends(get_db)):
    order.status = "refunded"
    db.commit()
    bus.publish("order.updated", {"id": order.id})
    return {"id": order.id, "status": order.status}
