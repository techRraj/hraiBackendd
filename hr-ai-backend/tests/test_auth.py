def test_login_ok(client):
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@hrtest.com", "password": "Admin@12345"},
    )
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_bad(client):
    r = client.post(
        "/api/v1/auth/login", json={"email": "admin@hrtest.com", "password": "wrong!"}
    )
    assert r.status_code == 401