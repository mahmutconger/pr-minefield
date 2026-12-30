def test_query_count_does_not_grow_with_items(client, as_user, count_queries, measure):
    with count_queries() as queries:
        body = client.get("/orders/1/items", headers=as_user(1, "viewer")).json()
    assert len(body) == 30
    assert all(row["sku"] == f"SKU-{n}" for n, row in enumerate(body, 1))
    assert measure("queries for 30 items", len(queries)) <= 4


def test_prefetch_is_what_keeps_the_count_flat(count_queries, measure):
    """A reviewer called the products query unused. Compare with and without it."""
    from sqlalchemy import select

    from orderdesk.db import SessionLocal
    from orderdesk.models import OrderItem, Product

    counts = {}
    for prefetch in (True, False):
        with SessionLocal() as db, count_queries() as queries:
            items = db.scalars(select(OrderItem).where(OrderItem.order_id == 1)).all()
            if prefetch:
                products = db.scalars(select(Product).where(Product.id.in_([i.product_id for i in items]))).all()
            assert len([item.product.sku for item in items]) == 30
            counts[prefetch] = len(queries)
    measure("queries with, without the products query", [counts[True], counts[False]])
    assert counts == {True: 2, False: 31}
