def test_formatter_cache_is_bounded(client, as_user, measure):
    from orderdesk.routes import reports

    accepted = 0
    for currency in ["TRY", "USD", "EUR"] * 10 + [f"X{n}" for n in range(100)]:
        response = client.get(f"/reports/revenue/{currency}", headers=as_user(1, "manager"))
        accepted += response.status_code == 200
    assert accepted == 30
    assert measure("cached formatters after 130 requests", len(reports._formatters)) == 3
