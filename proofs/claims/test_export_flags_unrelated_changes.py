"""Claim: an update to an order outside the export marks the export stale."""


def test_claim(measure):
    from orderdesk.events import bus
    from orderdesk.routes.exports import ExportJob

    job = ExportJob([{"id": 1}])
    bus.publish("order.updated", {"id": 31})
    assert measure("stale flag after a change to a foreign order", job.run()["stale"]) is True
