from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import require_role
from ..db import get_db
from ..models import User
from ..repository import tenant_orders

router = APIRouter(prefix="/exports")


class ExportJob:
    def __init__(self, rows: list[dict]) -> None:
        self.rows = rows

    def run(self) -> dict:
        return {"count": len(self.rows), "rows": self.rows}


@router.post("/orders")
def export_orders(
    user: User = Depends(require_role("clerk")), db: Session = Depends(get_db)
):
    rows = [
        {"id": order.id, "status": order.status, "total_cents": order.total_cents}
        for order in tenant_orders(db, user)
    ]
    return ExportJob(rows).run()
