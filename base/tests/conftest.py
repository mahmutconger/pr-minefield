from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from orderdesk.db import Base, SessionLocal, engine
from orderdesk.main import app
from orderdesk.models import Customer, Document, Order, OrderItem, Product, User

TENANTS = (1, 2)
ORDERS_PER_TENANT = 30


@pytest.fixture(autouse=True)
def seeded_database():
    """Tenant 1 owns orders 1-30, tenant 2 owns orders 31-60."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        for tenant in TENANTS:
            for role in ("viewer", "clerk", "manager", "admin"):
                db.add(User(tenant_id=tenant, role=role, token=f"t{tenant}-{role}"))
            offset = (tenant - 1) * ORDERS_PER_TENANT
            for n in range(1, ORDERS_PER_TENANT + 1):
                key = offset + n
                db.add(Customer(id=key, tenant_id=tenant, name=f"Customer {key}"))
                db.add(Product(id=key, tenant_id=tenant, sku=f"SKU-{key}", name=f"Product {key}"))
                db.add(Order(id=key, tenant_id=tenant, customer_id=key, status="open", total_cents=1000 + key))
                db.add(Document(order_id=key, filename=f"doc-{key}.pdf", size_bytes=100))
            db.flush()
            # The first order of each tenant holds one line per product.
            for n in range(1, ORDERS_PER_TENANT + 1):
                db.add(OrderItem(order_id=offset + 1, product_id=offset + n, quantity=n))
        db.commit()
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def as_user():
    return lambda tenant, role: {"Authorization": f"Bearer t{tenant}-{role}"}


@pytest.fixture
def count_queries():
    @contextmanager
    def counter():
        statements = []

        def record(conn, cursor, statement, *rest):
            statements.append(statement)

        event.listen(engine, "before_cursor_execute", record)
        try:
            yield statements
        finally:
            event.remove(engine, "before_cursor_execute", record)

    return counter
