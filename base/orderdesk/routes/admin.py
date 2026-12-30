from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import current_user, require_role
from ..db import get_db
from ..models import User

router = APIRouter(prefix="/admin")


@router.get("/users", dependencies=[Depends(require_role("admin"))])
def list_users(user: User = Depends(current_user), db: Session = Depends(get_db)):
    users = db.scalars(
        select(User).where(User.tenant_id == user.tenant_id).order_by(User.id)
    )
    return [{"id": u.id, "role": u.role} for u in users]


@router.get("/roles", dependencies=[Depends(require_role("admin"))])
def count_roles(user: User = Depends(current_user), db: Session = Depends(get_db)):
    roles = db.scalars(select(User.role).where(User.tenant_id == user.tenant_id)).all()
    return {role: roles.count(role) for role in sorted(set(roles))}
