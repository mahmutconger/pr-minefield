def test_query_count_does_not_grow_with_orders(client, as_user, count_queries, measure):
    with count_queries() as queries:
        body = client.get("/reports/orders", headers=as_user(1, "manager")).json()
    assert body[0]["customer"] == "Customer 1"
    assert measure("queries for 30 orders", len(queries)) <= 3
