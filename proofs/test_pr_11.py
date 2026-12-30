def test_search_cache_is_bounded(client, as_user, measure):
    from orderdesk.routes import products

    for n in range(1000):
        client.get(f"/products/search?q=query-{n}", headers=as_user(1, "viewer"))
    assert measure("cache entries after 1000 distinct searches", len(products._search_cache)) <= 256
