from app.models import Bike


def test_enterprise_public_pages_render(client, app):
    with app.app_context():
        bike = Bike.query.first()

    assert client.get("/store").status_code == 200
    assert client.get("/nearby").status_code == 200
    assert client.get("/ai-assistant").status_code == 200
    assert client.get(f"/configurator/{bike.id}").status_code == 200


def test_ai_and_finance_apis(client):
    search = client.get("/api/v1/search?q=velociti sport")
    assert search.status_code == 200
    assert "results" in search.get_json()

    chatbot = client.post("/api/v1/chatbot", json={"question": "How do I book service?"})
    assert chatbot.status_code == 200
    assert chatbot.get_json()["answer"]

    finance = client.get("/api/v1/finance?price=600000&rate=10&months=24")
    assert finance.status_code == 200
    assert finance.get_json()["emi"] > 0


def test_jwt_customer_api(client, app):
    response = client.post(
        "/api/v1/auth/token",
        json={"email": app.config["ADMIN_EMAIL"], "password": app.config["ADMIN_PASSWORD"]},
    )
    assert response.status_code == 200
    token = response.get_json()["access_token"]

    profile = client.get("/api/v1/customer/me", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.get_json()["email"] == app.config["ADMIN_EMAIL"]


def test_admin_report_download(client, app):
    client.post(
        "/auth/login",
        data={"email": app.config["ADMIN_EMAIL"], "password": app.config["ADMIN_PASSWORD"]},
        follow_redirects=True,
    )
    response = client.get("/admin/reports/sales.csv")
    assert response.status_code == 200
    assert response.mimetype == "text/csv"
