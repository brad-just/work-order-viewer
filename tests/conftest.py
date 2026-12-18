import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.seed import seed


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed(count=40)
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def custom_client(client):
    client.post("/login", data={"department": "Custom"})
    return client
