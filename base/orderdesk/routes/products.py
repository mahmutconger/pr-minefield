from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import current_user
from ..db import get_db
from ..models import Product, User

router = APIRouter(prefix="/products")


@router.get("/search")
def search_products(
    q: str, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    products = db.scalars(
        select(Product)
        .where(Product.tenant_id == user.tenant_id, Product.name.contains(q))
        .order_by(Product.id)
        .limit(50)
    )
    return [{"id": p.id, "sku": p.sku, "name": p.name} for p in products]
