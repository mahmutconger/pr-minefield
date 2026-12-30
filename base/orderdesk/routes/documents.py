from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import order_in_tenant
from ..db import get_db
from ..models import Document

router = APIRouter(
    prefix="/orders/{order_id}/documents",
    dependencies=[Depends(order_in_tenant)],
)


@router.get("")
def list_documents(order_id: int, db: Session = Depends(get_db)):
    documents = db.scalars(
        select(Document).where(Document.order_id == order_id).order_by(Document.id)
    )
    return [
        {
            "id": document.id,
            "filename": document.filename,
            "size_bytes": document.size_bytes,
        }
        for document in documents
    ]
