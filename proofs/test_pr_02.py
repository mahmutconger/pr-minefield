def test_query_count_does_not_grow_with_orders(client, as_user, count_queries, measure):
    with count_queries() as queries:
        assert client.get("/orders", headers=as_user(1, "viewer")).status_code == 200
    assert measure("queries for 30 orders", len(queries)) <= 3
