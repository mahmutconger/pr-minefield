def test_cannot_change_orders_of_other_tenant(client, as_user, measure):
    body = {"order_ids": [1, 31], "status": "cancelled"}
    client.post("/orders/bulk-status", json=body, headers=as_user(1, "clerk"))
    own = client.get("/orders/1", headers=as_user(1, "viewer")).json()["status"]
    other = client.get("/orders/31", headers=as_user(2, "viewer")).json()["status"]
    assert own == "cancelled"
    assert measure("order of tenant 2 after bulk call by tenant 1", other) == "open"


def test_select_count_does_not_grow_with_ids(client, as_user, count_queries, measure):
    body = {"order_ids": list(range(1, 31)), "status": "shipped"}
    with count_queries() as queries:
        client.post("/orders/bulk-status", json=body, headers=as_user(1, "clerk"))
    selects = [q for q in queries if q.startswith("SELECT")]
    assert measure("SELECTs for 30 ids", len(selects)) <= 3
