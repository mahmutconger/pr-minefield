from fastapi import Depends, FastAPI

from .auth import require_role
from .routes import admin, customers, documents, exports, orders, products, reports

app = FastAPI(title="orderdesk")
app.include_router(orders.router)
app.include_router(documents.router)
app.include_router(customers.router)
app.include_router(products.router)
app.include_router(exports.router)
app.include_router(reports.router)
app.include_router(admin.router, dependencies=[Depends(require_role("admin"))])
