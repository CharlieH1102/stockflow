from decimal import Decimal


def test_create_order(client, make_user, make_product):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    product = make_product(
        admin_headers,
        price=10.00,
        quantity=20
    )

    customer_headers = make_user(
        username="customer1"
    )

    response = client.post(
        "/orders",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": product["id"],
                    "quantity": 3
                }
            ]
        }
    )

    assert response.status_code == 201, response.json()

    order = response.json()

    assert order["id"] > 0
    assert Decimal(str(order["total_amount"])) == Decimal("30.00")

    response = client.get(
        f"/products/{product['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 17


def test_insufficient_inventory(
    client, make_user, make_product
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    product = make_product(
        admin_headers,
        quantity=5
    )

    customer_headers = make_user(
        username="customer1"
    )

    response = client.post(
        "/orders",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": product["id"],
                    "quantity": 10
                }
            ]
        }
    )

    assert response.status_code == 409, response.json()

    response = client.get(
        f"/products/{product['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 5


def test_order_transaction_rollback(
    client, make_user, make_product
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    keyboard = make_product(
        admin_headers,
        name="Keyboard",
        sku="KB-001",
        quantity=20
    )

    mouse = make_product(
        admin_headers,
        name="Mouse",
        sku="MS-001",
        quantity=5
    )

    customer_headers = make_user(
        username="customer1"
    )

    response = client.post(
        "/orders",
        headers=customer_headers,
        json={
            "items": [
                {
                    "product_id": keyboard["id"],
                    "quantity": 3
                },
                {
                    "product_id": mouse["id"],
                    "quantity": 10
                }
            ]
        }
    )

    assert response.status_code == 409, response.json()

    response = client.get(
        f"/products/{keyboard['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 20

    response = client.get(
        f"/products/{mouse['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 5

    response = client.get(
        "/orders",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_order_ownership(client, make_user, make_product):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    product = make_product(admin_headers)

    customer1_headers = make_user(
        username="customer1"
    )

    customer2_headers = make_user(
        username="customer2"
    )

    response = client.post(
        "/orders",
        headers=customer1_headers,
        json={
            "items": [
                {
                    "product_id": product["id"],
                    "quantity": 2
                }
            ]
        }
    )

    assert response.status_code == 201

    order_id = response.json()["id"]

    response = client.get(
        f"/orders/{order_id}",
        headers=customer1_headers
    )

    assert response.status_code == 200

    response = client.get(
        f"/orders/{order_id}",
        headers=customer2_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Order not found"


    response = client.get(
        f"/orders/{order_id}",
        headers=admin_headers
    )

    assert response.status_code == 200

    response = client.get(
        "/orders",
        headers=customer2_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_order_unauthenticated(client):

    response = client.get(
        "/orders",
    )

    assert response.status_code == 401




