def test_invoice_of_other_tenant_is_hidden(client, as_user, measure):
    assert client.get("/orders/1/invoice", headers=as_user(1, "viewer")).status_code == 200
    status = client.get("/orders/31/invoice", headers=as_user(1, "viewer")).status_code
    assert measure("tenant 1 reads invoice of tenant 2", status) == 404
