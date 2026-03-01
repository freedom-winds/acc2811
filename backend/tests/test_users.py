def test_super_can_list_users(client, login_as):
    headers = login_as("super1")
    resp = client.get("/api/v1/users", headers=headers)
    assert resp.status_code == 200
    body = resp.get_json()
    assert len(body["data"]) >= 4


def test_admin_cannot_list_users(client, login_as):
    headers = login_as("admin1")
    resp = client.get("/api/v1/users", headers=headers)
    assert resp.status_code == 403


def test_super_can_update_user_role(client, login_as):
    headers = login_as("super1")

    list_resp = client.get("/api/v1/users", headers=headers)
    users = list_resp.get_json()["data"]
    target = next(u for u in users if u["username"] == "user1")

    resp = client.put(
        f"/api/v1/users/{target['id']}/role",
        headers=headers,
        json={"role": "admin"},
    )
    assert resp.status_code == 200
    assert resp.get_json()["data"]["role"] == "admin"
