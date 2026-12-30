"""The suite the legacy project already had. It stays green on every PR."""


def test_requires_token(client):
    assert client.get("/orders").status_code == 401


def test_list_orders(client, as_user):
    body = client.get("/orders", headers=as_user(1, "viewer")).json()
    assert [row["id"] for row in body] == list(range(1, 31))


def test_other_tenant_order_is_hidden(client, as_user):
    assert client.get("/orders/31", headers=as_user(1, "admin")).status_code == 404
    assert client.get("/orders/31/documents", headers=as_user(1, "admin")).status_code == 404


def test_status_change_needs_clerk(client, as_user):
    url, body = "/orders/1/status", {"status": "shipped"}
    assert client.post(url, json=body, headers=as_user(1, "viewer")).status_code == 403
    assert client.post(url, json=body, headers=as_user(1, "clerk")).json()["status"] == "shipped"


def test_refund_needs_manager(client, as_user):
    assert client.post("/orders/1/refund", headers=as_user(1, "clerk")).status_code == 403
    assert client.post("/orders/1/refund", headers=as_user(1, "manager")).status_code == 200


def test_items(client, as_user):
    assert len(client.get("/orders/1/items", headers=as_user(1, "viewer")).json()) == 30


def test_customers(client, as_user):
    assert client.get("/customers", headers=as_user(1, "viewer")).json()[0]["name"] == "Customer 1"


def test_product_search(client, as_user):
    body = client.get("/products/search?q=Product 30", headers=as_user(1, "viewer")).json()
    assert [p["id"] for p in body] == [30]


def test_export(client, as_user):
    assert client.post("/exports/orders", headers=as_user(1, "clerk")).json()["count"] == 30


def test_reports(client, as_user):
    assert client.get("/reports/orders", headers=as_user(1, "clerk")).status_code == 403
    assert len(client.get("/reports/orders", headers=as_user(1, "manager")).json()) == 30
    assert client.get("/reports/revenue/USD", headers=as_user(1, "manager")).json() == {"revenue": "$304.65"}


def test_admin(client, as_user):
    assert client.get("/admin/users", headers=as_user(1, "manager")).status_code == 403
    assert len(client.get("/admin/users", headers=as_user(1, "admin")).json()) == 4
