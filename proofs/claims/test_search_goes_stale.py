"""Claim: a renamed product keeps its old name in cached searches."""


def test_claim(client, as_user, measure):
    from orderdesk.db import SessionLocal
    from orderdesk.models import Product

    url, headers = "/products/search?q=Product 30", as_user(1, "viewer")
    client.get(url, headers=headers)
    with SessionLocal() as db:
        db.get(Product, 30).name = "Renamed"
        db.commit()
    names = [p["name"] for p in client.get(url, headers=headers).json()]
    assert measure("search result after the rename", names) == ["Product 30"]
