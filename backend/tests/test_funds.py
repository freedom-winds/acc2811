from io import BytesIO
from pathlib import Path


def create_expense(client, headers, amount: str = "100.00"):
    return client.post(
        "/api/v1/funds/expense",
        headers=headers,
        data={
            "date": "2026-03-01",
            "payer": "admin1",
            "content": "class printer paper",
            "remark": "office",
            "amount": amount,
            "proofs": (BytesIO(b"fake-image"), "proof.jpg"),
        },
        content_type="multipart/form-data",
    )


def test_admin_can_create_expense(client, login_as):
    headers = login_as("admin1")
    resp = create_expense(client, headers)
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["data"]["status"] == 0
    assert body["data"]["proofs"][0].startswith("/uploads/")


def test_collect_formula_validation(client, login_as):
    headers = login_as("super1")
    resp = client.post(
        "/api/v1/funds/collect",
        headers=headers,
        json={
            "date": "2026-03-01",
            "attendees": 10,
            "per_capita": "10.00",
            "online_amount": "20.00",
            "offline_amount": "20.00",
        },
    )
    assert resp.status_code == 400


def test_board_balance_calculation(client, login_as):
    super_headers = login_as("super1")

    client.post(
        "/api/v1/funds/income",
        headers=super_headers,
        json={"date": "2026-03-01", "amount": "50.00", "income_type": "online"},
    )
    client.post(
        "/api/v1/funds/collect",
        headers=super_headers,
        json={
            "date": "2026-03-01",
            "attendees": 2,
            "per_capita": "30.00",
            "online_amount": "30.00",
            "offline_amount": "30.00",
        },
    )

    expense_resp = create_expense(client, super_headers, "40.00")
    expense_id = expense_resp.get_json()["data"]["id"]
    client.patch(
        f"/api/v1/funds/expense/{expense_id}/status",
        headers=super_headers,
        json={"status": 1},
    )

    board_resp = client.get("/api/v1/funds/board", headers=super_headers)
    body = board_resp.get_json()
    assert board_resp.status_code == 200
    assert body["data"]["total_balance"] == 70.0


def test_super_delete_expense_removes_image(client, login_as, app):
    headers = login_as("super1")
    created = create_expense(client, headers)
    proof_url = created.get_json()["data"]["proofs"][0]
    filename = proof_url.rsplit("/", 1)[-1]

    full_path = Path(app.config["UPLOAD_FOLDER"]) / filename
    assert full_path.exists()

    expense_id = created.get_json()["data"]["id"]
    delete_resp = client.delete(f"/api/v1/funds/record/expense/{expense_id}", headers=headers)
    assert delete_resp.status_code == 200
    assert not full_path.exists()


def test_super_records_include_rejected_expense(client, login_as):
    headers = login_as("super1")
    created = create_expense(client, headers, "32.00")
    expense_id = created.get_json()["data"]["id"]

    client.patch(
        f"/api/v1/funds/expense/{expense_id}/status",
        headers=headers,
        json={"status": 2},
    )

    resp = client.get("/api/v1/funds/records?page=1&size=50", headers=headers)
    assert resp.status_code == 200
    records = resp.get_json()["data"]["list"]
    rejected = [item for item in records if item["type"] == "expense" and item["id"] == expense_id]
    assert rejected
    assert rejected[0]["status"] == 2


def test_non_super_cannot_list_all_records(client, login_as):
    headers = login_as("admin1")
    resp = client.get("/api/v1/funds/records", headers=headers)
    assert resp.status_code == 403
