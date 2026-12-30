from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_db
from .models import Order, User

# A user passes require_role(x) when their rank is at least the rank of x.
ROLE_RANK = {
    "viewer": 0,
    "clerk": 1,
    "manager": 2,
    "admin": 3,
}


def current_user(
    authorization: str = Header(default=""), db: Session = Depends(get_db)
) -> User:
    token = authorization.removeprefix("Bearer ")
    user = db.scalar(select(User).where(User.token == token))
    if user is None:
        raise HTTPException(401, "invalid token")
    return user


def require_role(minimum: str):
    def check(user: User = Depends(current_user)) -> User:
        if ROLE_RANK[user.role] < ROLE_RANK[minimum]:
            raise HTTPException(403, "insufficient role")
        return user

    return check


def order_in_tenant(
    order_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> Order:
    order = db.get(Order, order_id)
    if order is None or order.tenant_id != user.tenant_id:
        raise HTTPException(404, "order not found")
    return order
