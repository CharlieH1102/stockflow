import os
import secrets
from pathlib import Path

import pytest
from dotenv import dotenv_values
from sqlalchemy import text
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[1]

test_config = dotenv_values(ROOT_DIR / ".env.test")

required_variables = [
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD"
]


for variable in required_variables:
    if not test_config.get(variable):
        raise RuntimeError(
            f"Missing test cofiguration: {variable}"
        )

if (
    test_config["DB_NAME"] != "stockflow_test"
    or test_config["DB_USER"] != "stockflow_test_user"
    or test_config["DB_HOST"] != "localhost"
):
    raise RuntimeError("Unsafe test database configuration")

for variable in required_variables:
    os.environ[variable] = test_config[variable]

os.environ["JWT_SECRET_KEY"] = secrets.token_hex(32)
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] ="30"

from app.database import engine
from app.main import app


def verify_test_database(connection):
    database, username = connection.execute(
        text("SELECT current_database(), current_user")
    ).one()

    if (
        database != "stockflow_test"
        or  username != "stockflow_test_user"
    ):
        raise RuntimeError("Tests connected to the wrong database")

@pytest.fixture(scope="session")
def test_database():
    with engine.connect() as connection:
        verify_test_database(connection)

    alembic_config = Config(
        str(ROOT_DIR / "alembic.ini")
    )

    command.upgrade(alembic_config, "head")

    yield

    engine.dispose()


@pytest.fixture()
def client(test_database):
    with engine.begin() as connection:
        verify_test_database(connection)

        connection.execute(
            text(
                "TRUNCATE TABLE order_items, orders, "
                "products, users RESTART IDENTITY"
            )
        )


    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def make_user(client):
    def create_user(
        username="customer1",
        password="StockFlowTest123!",
        role="customer"
    ):
        response = client.post(
            "/auth/register",
            json={
                "username": username,
                "password": password
            }
        )

        assert response.status_code == 201

        if role == "admin":
            with engine.begin() as connection:
                verify_test_database(connection)

                connection.execute(
                    text(
                        "UPDATE users SET role = 'admin' "
                        "WHERE username = :username"
                    ),
                    {"username": username}
                )

        response = client.post(
            "/auth/login",
            data={
                "username": username,
                "password": password
            }
        )

        assert response.status_code == 200

        token = response.json()["access_token"]

        return {
                "Authorization": f"Bearer {token}"
            }

    return create_user


@pytest.fixture()
def make_product(client):
    def create_product(
            headers,
            name="Mechanical Keyboard",
            sku="KB-001",
            price=79.99,
            quantity=20,
            reorder_level=5
    ):
        response = client.post(
            "/products",
            headers=headers,
            json={
                "name": name,
                "sku": sku,
                "price": price,
                "quantity": quantity,
                "reorder_level": reorder_level
            }
        )

        assert response.status_code == 201

        return response.json()

    return create_product




