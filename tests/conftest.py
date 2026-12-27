import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app as fastapi_app
from app.database import Base, get_db
import app.models


TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False,
)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=test_engine)
    test_db = TestingSessionLocal()
    try:
        yield test_db
    finally:
        test_db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    fastapi_app.dependency_overrides[get_db] = override_get_db

    with TestClient(fastapi_app) as test_client:
        yield test_client

    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def registered_user(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "testpassword123",
        },
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def auth_headers(client, registered_user):
    response = client.post(
        "/auth/token",
        data={
            "username": "test@example.com",
            "password": "testpassword123",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def second_user_headers(client):
    register_response = client.post(
        "/auth/register",
        json={
            "name": "Second User",
            "email": "second@example.com",
            "password": "secondpassword123",
        },
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/token",
        data={
            "username": "second@example.com",
            "password": "secondpassword123",
        },
    )

    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    return {
        "Authorization": f"Bearer {token}"
    }