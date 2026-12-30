def test_summary_of_other_tenant_is_hidden(client, as_user, measure):
    own = client.get("/orders/1/documents/summary", headers=as_user(1, "viewer"))
    assert own.json() == {"count": 1, "total_bytes": 100}
    other = client.get("/orders/31/documents/summary", headers=as_user(1, "viewer"))
    assert measure("tenant 1 reads summary of tenant 2", other.status_code) == 404
