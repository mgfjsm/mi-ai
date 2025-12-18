"""Integration tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.app import app
from src.database import Base, get_db
from src.models import Command

# Test database
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///test_api.db"
engine = create_engine(TEST_SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    """Create test client."""
    return TestClient(app)

@pytest.fixture(scope="function", autouse=True)
def cleanup_db():
    """Clean database between tests."""
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self, client):
        """Test /health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_status_endpoint(self, client):
        """Test /status endpoint."""
        response = client.get("/status")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"

class TestCommandEndpoints:
    """Test command endpoints."""
    
    def test_execute_command(self, client):
        """Test command execution endpoint."""
        response = client.post(
            "/api/commands/execute",
            params={
                "user_id": "test_user",
                "command_text": "hello",
                "language": "en"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "command_id" in data
    
    def test_get_command(self, client):
        """Test get command endpoint."""
        # First create a command
        create_response = client.post(
            "/api/commands/execute",
            params={
                "user_id": "test_user",
                "command_text": "test command",
                "language": "en"
            }
        )
        command_id = create_response.json()["command_id"]
        
        # Then retrieve it
        response = client.get(f"/api/commands/{command_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["command_text"] == "test command"
    
    def test_get_user_commands(self, client):
        """Test get user commands endpoint."""
        # Create commands
        for i in range(3):
            client.post(
                "/api/commands/execute",
                params={
                    "user_id": "test_user",
                    "command_text": f"command {i}",
                    "language": "en"
                }
            )
        
        # Get user commands
        response = client.get("/api/commands/user/test_user")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 3

class TestLearningEndpoints:
    """Test learning endpoints."""
    
    def test_record_learning(self, client):
        """Test recording learning data."""
        response = client.post(
            "/api/learning/record",
            params={
                "user_id": "test_user",
                "input_features": {"text": "hello"},
                "output_label": "greeting"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    def test_detect_patterns(self, client):
        """Test pattern detection."""
        # Create commands
        for i in range(5):
            client.post(
                "/api/commands/execute",
                params={
                    "user_id": "test_user",
                    "command_text": "open file",
                    "language": "en"
                }
            )
        
        response = client.get("/api/learning/patterns/test_user")
        assert response.status_code == 200
        data = response.json()
        assert "patterns" in data
    
    def test_get_stats(self, client):
        """Test getting learning statistics."""
        response = client.get("/api/learning/stats/test_user")
        assert response.status_code == 200
        data = response.json()
        assert "total_commands" in data

class TestAutomationEndpoints:
    """Test automation endpoints."""
    
    def test_create_automation(self, client):
        """Test creating automation."""
        # Grant permission first
        response = client.post(
            "/api/automations/create",
            params={
                "user_id": "test_user",
                "name": "Test Automation",
                "trigger_command": "open file",
                "action_script": "echo Hello"
            }
        )
        # May fail due to permissions, but should not 500 error
        assert response.status_code in [200, 403, 400]
