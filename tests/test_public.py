from app.models import Bike


def test_home_page_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"proinfinum Bikes" in response.data


def test_products_page_renders(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert b"Premium Motorcycles" in response.data


def test_product_detail_renders(client, app):
    with app.app_context():
        slug = Bike.query.first().slug
    response = client.get(f"/products/{slug}")
    assert response.status_code == 200
    assert b"EMI Calculator" in response.data


def test_api_bikes_returns_seeded_data(client):
    response = client.get("/api/v1/bikes")
    assert response.status_code == 200
    assert len(response.get_json()) >= 5
