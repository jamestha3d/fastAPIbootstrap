from src.db.main import get_session
from src.auth.dependencies import RoleChecker, AccessTokenBearer, RefreshTokenBearer
from src import app
from unittest.mock import Mock
import pytest
from fastapi.testclient import TestClient

mock_session = Mock()

mock_user_service = Mock()

mock_book_service = Mock()

def get_mock_session():
    yield mock_session

access_token_bearer = AccessTokenBearer()
refresh_token_bearer = RefreshTokenBearer()
role_checker = RoleChecker(['admin'])

def get_mock_access_token_bearer():
    return access_token_bearer

def get_mock_refresh_token_bearer():
    return refresh_token_bearer


app.dependency_overrides[get_session] = get_mock_session  # This overrides the get_session dependency to return the mock session so that when testing we  are using mock db etc
app.dependency_overrides[role_checker] = Mock()
app.dependency_overrides[refresh_token_bearer] = Mock()
app.dependency_overrides[access_token_bearer] = Mock()
# Mock objects for testing, 
@pytest.fixture
def fake_session():
    return mock_session

@pytest.fixture
def fake_user_service():
    return mock_user_service


@pytest.fixture
def fake_book_service():
    return mock_book_service

@pytest.fixture
def test_client():
    return TestClient(app)