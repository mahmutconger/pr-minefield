def test_query_count_does_not_grow_with_customers(client, as_user, count_queries, measure):
    with count_queries() as queries:
        body = client.get("/customers", headers=as_user(1, "viewer")).json()
    assert body[0]["open_balance_cents"] == 1001
    assert measure("queries for 30 customers", len(queries)) <= 3
