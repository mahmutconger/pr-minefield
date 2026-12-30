from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import current_user
from ..db import get_db
from ..models import Customer, User

router = APIRouter(prefix="/customers")


@router.get("")
def list_customers(user: User = Depends(current_user), db: Session = Depends(get_db)):
    customers = db.scalars(
        select(Customer)
        .where(Customer.tenant_id == user.tenant_id)
        .order_by(Customer.id)
    )
    return [
        {
            "id": customer.id,
            "name": customer.name,
        }
        for customer in customers
    ]
