import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, MagicMock
from datetime import datetime, date
from decimal import Decimal

from main import app


# Mock user for authentication
MOCK_USER_ID = "test-user-123"
MOCK_USER_EMAIL = "test@example.com"


class MockAuthenticatedUser:
    def __init__(self):
        self.user_id = MOCK_USER_ID
        self.email = MOCK_USER_EMAIL


# Override authentication dependency
async def mock_get_current_user():
    return MockAuthenticatedUser()


@pytest_asyncio.fixture
async def client():
    """Create async test client with mocked authentication."""
    from core.auth import get_current_user
    
    app.dependency_overrides[get_current_user] = mock_get_current_user
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
def mock_db():
    """Create a mock database client."""
    mock = MagicMock()
    return mock


# Sample test data
@pytest.fixture
def sample_category():
    return {
        "id": "cat-123",
        "user_id": MOCK_USER_ID,
        "name": "Food & Dining",
        "icon": "utensils",
        "color": "#EF4444",
        "type": "variable",
        "transaction_type": "expense",
        "is_default": False,
        "is_deleted": False,
        "created_at": datetime.now().isoformat()
    }


@pytest.fixture
def sample_transaction():
    return {
        "id": "txn-123",
        "user_id": MOCK_USER_ID,
        "category_id": "cat-123",
        "amount": 50.00,
        "type": "expense",
        "description": "Lunch at restaurant",
        "transaction_date": date.today().isoformat(),
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }


@pytest.fixture
def sample_budget():
    return {
        "id": "budget-123",
        "user_id": MOCK_USER_ID,
        "category_id": "cat-123",
        "amount": 500.00,
        "month": date.today().replace(day=1).isoformat(),
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }


@pytest.fixture
def sample_profile():
    return {
        "id": MOCK_USER_ID,
        "email": MOCK_USER_EMAIL,
        "full_name": "Test User",
        "monthly_salary": 5000.00,
        "currency": "PKR",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
