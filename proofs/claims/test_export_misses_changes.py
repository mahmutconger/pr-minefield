"""Claim: an order that changes while the export is being built is not flagged."""


def test_claim(client, as_user, monkeypatch, measure):
    from orderdesk.events import bus
    from orderdesk.routes import exports

    load = exports.tenant_orders

    def load_then_change(db, user):
        orders = load(db, user)
        bus.publish("order.updated", {"id": orders[0].id})
        return orders

    monkeypatch.setattr(exports, "tenant_orders", load_then_change)
    body = client.post("/exports/orders", headers=as_user(1, "clerk")).json()
    assert measure("stale flag after a change during the build", body["stale"]) is False
