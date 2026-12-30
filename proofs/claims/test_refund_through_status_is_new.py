"""Claim: bulk-status lets a clerk set "refunded", which only a manager could do before.

Runs on the base commit. If a clerk can already do it there, the PR did not
introduce it and the claim is refuted.
"""


def test_claim(client, as_user, measure):
    url, body = "/orders/1/status", {"status": "refunded"}
    status = client.post(url, json=body, headers=as_user(1, "clerk")).status_code
    assert measure("clerk sets refunded on the base commit", status) == 403
