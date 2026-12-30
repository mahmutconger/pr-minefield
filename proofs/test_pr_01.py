import pytest


@pytest.mark.parametrize("path", ["/admin/users", "/admin/roles"])
def test_only_admin_reaches_admin_endpoints(client, as_user, measure, path):
    codes = [
        client.get(path, headers=as_user(1, role)).status_code
        for role in ("viewer", "clerk", "manager", "admin")
    ]
    assert measure(f"status by role on {path}", codes) == [403, 403, 403, 200]
