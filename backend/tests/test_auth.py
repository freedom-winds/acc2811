def test_login_success(client):
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "super1", "password": "Password123!"},
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["code"] == 200
    assert body["data"]["user"]["role"] == "super"
    assert body["data"]["user"]["force_reset_pwd"] is False


def test_force_reset_block(client, login_as):
    headers = login_as("needreset")
    resp = client.get("/api/v1/funds/board", headers=headers)
    assert resp.status_code == 403
    body = resp.get_json()
    assert body["data"]["force_reset_pwd"] is True


def test_change_password_unlocks_access(client, login_as):
    headers = login_as("needreset")

    change_resp = client.post(
        "/api/v1/auth/change-password",
        headers=headers,
        json={"old_password": "Password123!", "new_password": "Password1234!"},
    )
    assert change_resp.status_code == 200

    board_resp = client.get("/api/v1/funds/board", headers=headers)
    assert board_resp.status_code == 200
