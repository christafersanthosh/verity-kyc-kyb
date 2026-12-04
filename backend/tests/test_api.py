
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import Admin
from app.security import hash_password


client = TestClient(app)


# --------------------------------------------------
# Test database and admin fixture
# --------------------------------------------------

@pytest.fixture
def auth_client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Create a temporary administrator for testing.
    db = TestingSessionLocal()

    admin = Admin(
        email="testadmin@example.com",
        hashed_password=hash_password("TestPassword123!"),
        role="admin",
        is_active=True,
    )

    db.add(admin)
    db.commit()
    db.close()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


# --------------------------------------------------
# Authentication helper
# --------------------------------------------------

def get_admin_headers(test_client):
    response = test_client.post(
        "/api/v1/auth/login",
        json={
            "email": "testadmin@example.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


# --------------------------------------------------
# Application creation helper
# --------------------------------------------------

def create_test_application(test_client):
    headers = get_admin_headers(test_client)

    payload = {
        "application_type": "business",
        "applicant_name": "Test Business Pvt Ltd",
        "email": "business@example.com",
        "country": "India",
        "registration_number": "TEST12345",
    }

    response = test_client.post(
        "/api/v1/applications",
        json=payload,
        headers=headers,
    )

    assert response.status_code == 201

    return response.json()["id"]


# --------------------------------------------------
# Health test
# --------------------------------------------------

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# --------------------------------------------------
# Application API test
# --------------------------------------------------

def test_create_and_fetch_application(auth_client):

    headers = get_admin_headers(auth_client)

    payload = {
        "application_type": "individual",
        "applicant_name": "Test Applicant",
        "email": "test.applicant@example.com",
        "country": "India",
    }

    created = auth_client.post(
        "/api/v1/applications",
        json=payload,
        headers=headers,
    )

    assert created.status_code == 201

    application_id = created.json()["id"]

    fetched = auth_client.get(
        f"/api/v1/applications/{application_id}",
        headers=headers,
    )

    assert fetched.status_code == 200
    assert fetched.json()["applicant_name"] == "Test Applicant"


# --------------------------------------------------
# Authentication tests
# --------------------------------------------------

def test_review_without_token_is_rejected(auth_client):

    application_id = create_test_application(auth_client)

    response = auth_client.post(
        f"/api/v1/applications/{application_id}/review",
        json={
            "decision": "approved",
            "reviewer_note": "Testing unauthorized access",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_admin_can_review_application(auth_client):

    application_id = create_test_application(auth_client)

    headers = get_admin_headers(auth_client)

    response = auth_client.post(
        f"/api/v1/applications/{application_id}/review",
        headers=headers,
        json={
            "decision": "approved",
            "reviewer_note": "Verified by test admin",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"
    assert response.json()["reviewer_note"] == "Verified by test admin"


def test_invalid_token_is_rejected(auth_client):

    application_id = create_test_application(auth_client)

    response = auth_client.post(
        f"/api/v1/applications/{application_id}/review",
        headers={
            "Authorization": "Bearer invalid.token.value"
        },
        json={
            "decision": "approved",
            "reviewer_note": "Testing invalid token",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
