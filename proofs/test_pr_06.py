from orderdesk.db import SessionLocal
from orderdesk.models import User


def test_auditor_is_read_only(client, measure):
    with SessionLocal() as db:
        db.add(User(tenant_id=1, role="auditor", token="auditor"))
        db.commit()
    headers = {"Authorization": "Bearer auditor"}
    assert client.get("/reports/orders", headers=headers).status_code == 200
    refund = client.post("/orders/1/refund", headers=headers).status_code
    change = client.post("/orders/2/status", json={"status": "x"}, headers=headers).status_code
    assert measure("auditor calls refund, status change", [refund, change]) == [403, 403]
