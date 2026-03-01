def test_super_can_export_excel(client, login_as):
    headers = login_as("super1")

    client.post(
        "/api/v1/funds/income",
        headers=headers,
        json={"date": "2026-03-01", "amount": "88.00", "income_type": "offline"},
    )

    resp = client.get(
        "/api/v1/export/excel?start_date=2026-03-01&end_date=2026-03-10",
        headers=headers,
    )
    assert resp.status_code == 200
    assert "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" in resp.content_type
    assert len(resp.data) > 100


def test_non_super_cannot_export(client, login_as):
    headers = login_as("admin1")
    resp = client.get(
        "/api/v1/export/excel?start_date=2026-03-01&end_date=2026-03-10",
        headers=headers,
    )
    assert resp.status_code == 403
