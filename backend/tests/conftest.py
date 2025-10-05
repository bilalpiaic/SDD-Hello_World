"""
Pytest Configuration and Fixtures
"""

import pytest
import asyncio
from typing import Generator, AsyncGenerator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.config import settings
from main import app


# Test database URL (in-memory SQLite for tests)
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
def db_engine():
    """
    Create a test database engine.
    Uses in-memory SQLite for speed and isolation.
    """
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=False,
    )

    # Enable foreign keys for SQLite
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Create all tables
    Base.metadata.create_all(bind=engine)

    yield engine

    # Drop all tables after test
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine) -> Generator[Session, None, None]:
    """
    Create a test database session.
    Each test gets a fresh session that rolls back after the test.
    """
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=db_engine
    )

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db_session) -> Generator[TestClient, None, None]:
    """
    Create a test client with overridden database dependency.
    """

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    """Sample user data for tests."""
    return {
        "email": "test@example.com",
        "google_id": "google_123456",
        "display_name": "Test User",
        "avatar_url": "https://example.com/avatar.jpg",
    }


@pytest.fixture
def test_oauth_token_data():
    """Sample OAuth token data for tests."""
    return {
        "provider": "xero",
        "access_token": "test_access_token",
        "refresh_token": "test_refresh_token",
        "token_type": "Bearer",
        "scope": ["accounting.transactions", "accounting.contacts"],
        "xero_tenant_id": "tenant_123",
        "xero_tenant_name": "Test Company",
    }


@pytest.fixture
def authenticated_user_session(db_session):
    """
    Create an authenticated user with valid session token.
    
    Returns:
        tuple: (user, session_token)
    """
    from app.models.user import User
    from app.models.session import Session as SessionModel
    from datetime import datetime, timedelta
    import jwt
    
    # Create user
    user = User(
        email="authenticated@example.com",
        google_id="auth_user_123",
        display_name="Authenticated User",
        avatar_url="https://example.com/avatar.jpg"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    # Create session
    session = SessionModel(
        user_id=user.id,
        jwt_token_hash="session_hash_123",
        expires_at=datetime.utcnow() + timedelta(days=7),
        last_activity_at=datetime.utcnow(),
        is_active=True,
        ip_address="127.0.0.1",
        user_agent="TestClient/1.0"
    )
    db_session.add(session)
    db_session.commit()
    
    # Generate JWT token
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "session_id": str(session.id),
        "exp": datetime.utcnow() + timedelta(days=7),
        "iat": datetime.utcnow()
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm="HS256"
    )
    
    return user, token


@pytest.fixture
def mock_google_oauth():
    """Mock Google OAuth responses for testing."""
    return {
        "token_response": {
            "access_token": "mock_google_access_token",
            "token_type": "Bearer",
            "expires_in": 3600,
            "id_token": "mock_google_id_token",
            "scope": "openid email profile"
        },
        "userinfo": {
            "sub": "google_user_123",
            "email": "google@example.com",
            "name": "Google User",
            "picture": "https://example.com/google_avatar.jpg",
            "email_verified": True
        }
    }


@pytest.fixture
def mock_xero_oauth():
    """Mock Xero OAuth responses for testing."""
    return {
        "token_response": {
            "access_token": "mock_xero_access_token",
            "token_type": "Bearer",
            "expires_in": 1800,
            "refresh_token": "mock_xero_refresh_token",
            "scope": "accounting.transactions offline_access"
        },
        "connections": [
            {
                "id": "tenant-uuid-1",
                "tenantId": "tenant-uuid-1",
                "tenantType": "ORGANISATION",
                "tenantName": "Test Business Ltd",
                "createdDateUtc": "2020-01-01T00:00:00Z"
            }
        ]
    }


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "contract: Contract tests (API endpoint contracts)"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests (full flow tests)"
    )
    config.addinivalue_line(
        "markers", "unit: Unit tests (isolated component tests)"
    )
    config.addinivalue_line(
        "markers", "performance: Performance tests (speed/load tests)"
    )
