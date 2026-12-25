def test_create_product_as_admin(client, make_user):
    headers = make_user(
        username="admin1", 
        role="admin"
    )

    response = client.post(
        "/products",
        headers=headers,
        json={
            "name": "Mechanical Keyboard",
             "sku": "KB-001",
            "price": 79.99,
            "quantity": 20,
            "reorder_level": 5
        }
    )

    assert response.status_code == 201

    product = response.json()

    assert product["id"] > 0
    assert product["name"] == "Mechanical Keyboard"
    assert product["sku"] == "KB-001"
    assert product["quantity"] == 20
    assert product["reorder_level"] == 5


def test_create_product_as_customer(client, make_user):
    headers = make_user()

    response = client.post(
        "/products",
        headers=headers,
        json={
            "name": "Mechanical Keyboard",
            "sku": "KB-001",
            "price": 79.99,
            "quantity": 20,
            "reorder_level": 5
        }
    )

    assert response.status_code == 403


def test_create_unauthenticated(client):
    response = client.post(
        "/products",
        json={
            "name": "Mechanical Keyboard",
            "sku": "KB-001",
            "price": 79.99,
            "quantity": 20,
            "reorder_level": 5
        }
    )

    assert response.status_code == 401


def test_get_product(client, make_user, make_product):
    headers = make_user(role="admin")
    product = make_product(headers)

    response = client.get(
        f"/products/{product['id']}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == product["id"]
    assert response.json()["name"] == product["name"]
    assert response.json()["sku"] == product["sku"]


def test_get_nonexistent_product(client, make_user):
    headers = make_user()

    response = client.get(
        "/products/999999",
        headers=headers
    )

    assert response.status_code == 404


def test_get_product_as_customer(
        client, make_user, make_product
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    product = make_product(admin_headers)

    customer_headers = make_user(
        username="cusomer1"
    )

    response = client.get(
        f"/products/{product['id']}",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == product["id"]

def test_update_product_as_admin(
        client, make_user, make_product
):
    headers = make_user(role="admin")
    product = make_product(headers)

    response = client.put(
        f"/products/{product['id']}",
        headers=headers,
        json={
            "name": "Updated Keyboard",
            "sku": "KB-001",
            "price": 89.99,
            "quantity": 30,
            "reorder_level": 10
        }
    )

    assert response.status_code == 200

    updated = response.json()

    assert updated["id"] == product["id"]
    assert updated["name"] == "Updated Keyboard"
    assert updated["quantity"] == 30
    assert updated["reorder_level"] == 10

    response = client.get(
        f"/products/{product['id']}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 30
    assert response.json()["name"] == "Updated Keyboard"

def test_update_product_as_customer(
    client, make_user, make_product
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    product = make_product(admin_headers)

    customer_headers = make_user(
        username="customer1"
    )

    response = client.put(
        f"/products/{product['id']}",
        headers=customer_headers,
        json={
            "name": "Unauthorized Update",
            "sku": "KB-001",
            "price": 89.99,
            "quantity": 100,
            "reorder_level": 10
        }
    )

    assert response.status_code == 403

def test_update_nonexistent_product(
    client, make_user
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    response = client.put(
        "/products/99999",
        headers=admin_headers,
        json={
            "name": "Updated Keyboard",
            "sku": "KB-001",
            "price": 89.99,
            "quantity": 30,
            "reorder_level": 10
        }
    )

    assert response.status_code == 404


def test_delete_product_as_admin(
        client, make_user, make_product
):
    headers = make_user(role="admin")
    product = make_product(headers)

    response = client.delete(
        f"/products/{product['id']}",
        headers=headers
    )

    assert response.status_code == 200

    response = client.get(
        f"/products/{product['id']}",
        headers=headers
    )

    assert response.status_code == 404


def test_delete_product_as_customer(
        client, make_user, make_product
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    product = make_product(admin_headers)

    customer_headers = make_user(
        username="customer1"
    )

    response = client.delete(
        f"/products/{product['id']}",
        headers=customer_headers
    )

    assert response.status_code == 403

    response = client.get(
        f"/products/{product['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200

def test_delete_nonexistent_product(
        client, make_user
):
    admin_headers = make_user(
        username="admin1",
        role="admin"
    )

    response = client.delete(
        "/products/99999",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_create_product_negative_price(client, make_user):
    headers = make_user(role="admin")

    response = client.post(
        "/products",
        headers=headers,
        json={
            "name": "Mechanical Keyboard",
            "sku": "KB-001",
            "price": -10.00,
            "quantity": 20,
            "reorder_level": 5
        }
    )

    assert response.status_code == 422

def test_create_product_duplicate_sku(
        client, make_user, make_product
):
    headers = make_user(role="admin")
    make_product(headers, sku="KB-001")

    response = client.post(
        "/products",
        headers=headers,
        json={
            "name": "Gaming Keyboard",
            "sku": "KB-001",
            "price": 99.99,
            "quantity": 15,
            "reorder_level": 5
        }
    )

    assert response.status_code == 409

def test_create_product_missing_name(client, make_user):
    headers = make_user(role="admin")

    response = client.post(
        "/products",
        headers=headers,
        json={
            "sku": "KB-001",
            "price": 79.99,
            "quantity": 20,
            "reorder_level": 5
        }
    )

    assert response.status_code == 422


def test_create_product_negative_quantity(client, make_user):
    headers = make_user(role="admin")

    response = client.post(
        "/products",
        headers=headers,
        json={
        "name": "Gaming Keyboard",
        "sku": "KB-001",
        "price": 99.99,
        "quantity": -5,
        "reorder_level": 5
        }
    )

    assert response.status_code == 422


def test_list_products(client, make_user, make_product):
    headers = make_user(role="admin")

    make_product(headers, name="Keyboard", sku="KB-001")
    make_product(headers, name="Mouse", sku="MS-001")

    response = client.get(
        "/products",
        headers=headers
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 2
    assert {p["sku"] for p in products} == {
        "KB-001", "MS-001"
    }

def test_product_pagination(
    client, make_user, make_product
):
    headers = make_user(role="admin")

    make_product(headers, name="Keyboard", sku="KB-001")
    make_product(headers, name="Mouse", sku="MS-001")
    make_product(headers, name="Monitor", sku="MN-001")

    first_page = client.get(
        "/products",
        headers=headers,
        params={"limit": 2, "skip": 0}
    )

    second_page = client.get(
        "/products",
        headers=headers,
        params={"limit": 2, "skip": 2}
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200

    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1

    first_ids = {p["id"] for p in first_page.json()}
    second_ids = {p["id"] for p in second_page.json()}

    assert first_ids.isdisjoint(second_ids)


def test_product_search(client, make_user, make_product):
    headers = make_user(role="admin")

    make_product(headers, name="Keyboard", sku="KB-001")
    make_product(headers, name="Mouse", sku="MS-001")

    response = client.get(
        "/products",
        headers=headers,
        params={"search": "Keyboard"}
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 1
    assert products[0]["name"] == "Keyboard"

def test_invalid_product_pagination(client, make_user):
    headers = make_user()

    response = client.get(
        "/products",
        headers=headers,
        params={"limit": -1, "skip": 0}
    )

    assert response.status_code == 422





        

