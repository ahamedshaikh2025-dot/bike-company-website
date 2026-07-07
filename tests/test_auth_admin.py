def test_admin_login_and_dashboard(client, app):
    response = client.post(
        "/auth/login",
        data={"email": app.config["ADMIN_EMAIL"], "password": app.config["ADMIN_PASSWORD"]},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Customer Dashboard" in response.data or b"proinfinum Command Center" in response.data


def test_admin_dashboard_requires_login(client):
    response = client.get("/admin/", follow_redirects=False)
    assert response.status_code in {302, 401}


def test_emi_api(client):
    response = client.get("/api/v1/emi?principal=600000&rate=10&months=24")
    assert response.status_code == 200
    assert response.get_json()["emi"] > 0
