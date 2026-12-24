def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to StockFlow"
    }


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }


def test_version(client):
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {
        "application": "StockFlow",
        "version": "0.1.0"
    }

def test_products_unauthenticated(client):
    response = client.get("/products")

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Not authenticated"
    }
