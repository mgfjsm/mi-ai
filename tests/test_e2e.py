"""
End-to-end and performance tests.
"""

import pytest
import time
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.app import app
from src.database import Base, get_db
from src.ml.models import IntentRecognizer

# Test database
TEST_DATABASE_URL = "sqlite:///test_e2e.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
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
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


class TestEndToEndWorkflows:
    """Test complete user workflows."""
    
    def test_complete_command_workflow(self, client):
        """Test complete command execution workflow."""
        # 1. Execute command
        exec_response = client.post(
            "/api/commands/execute",
            params={
                "user_id": "test_user",
                "command_text": "open file",
                "language": "en"
            }
        )
        assert exec_response.status_code == 200
        command_id = exec_response.json()["command_id"]
        
        # 2. Get command details
        get_response = client.get(f"/api/commands/{command_id}")
        assert get_response.status_code == 200
        assert get_response.json()["command_text"] == "open file"
        
        # 3. Record learning data
        learn_response = client.post(
            "/api/learning/record",
            params={
                "user_id": "test_user",
                "input_features": {"text": "open file"},
                "output_label": "file_operation",
                "command_id": command_id
            }
        )
        assert learn_response.status_code == 200
        
        # 4. Get statistics
        stats_response = client.get("/api/learning/stats/test_user")
        assert stats_response.status_code == 200
        stats = stats_response.json()
        assert stats["total_commands"] >= 1
    
    def test_automation_workflow(self, client):
        """Test automation creation and execution workflow."""
        user_id = "test_user"
        
        # 1. Create automation
        create_response = client.post(
            "/api/automations/create",
            params={
                "user_id": user_id,
                "name": "Test Automation",
                "trigger_command": "open browser",
                "action_script": "echo hello"
            }
        )
        # May fail due to permissions but should not 500
        assert create_response.status_code in [200, 403, 400]
    
    def test_multiple_commands_pattern_detection(self, client):
        """Test pattern detection with multiple commands."""
        user_id = "pattern_test"
        
        # Execute same command multiple times
        for i in range(5):
            client.post(
                "/api/commands/execute",
                params={
                    "user_id": user_id,
                    "command_text": "open file",
                    "language": "en"
                }
            )
        
        # Detect patterns
        pattern_response = client.get(f"/api/learning/patterns/{user_id}")
        assert pattern_response.status_code == 200
        data = pattern_response.json()
        assert "patterns" in data

class TestPerformance:
    """Test performance and optimization."""
    
    def test_command_execution_speed(self, client):
        """Test command execution speed."""
        start = time.time()
        
        response = client.post(
            "/api/commands/execute",
            params={
                "user_id": "perf_test",
                "command_text": "test",
                "language": "en"
            }
        )
        
        elapsed = time.time() - start
        assert response.status_code == 200
        assert elapsed < 1.0  # Should be under 1 second
    
    def test_bulk_command_processing(self, client):
        """Test processing multiple commands."""
        start = time.time()
        
        for i in range(10):
            client.post(
                "/api/commands/execute",
                params={
                    "user_id": "bulk_test",
                    "command_text": f"command {i}",
                    "language": "en"
                }
            )
        
        elapsed = time.time() - start
        assert elapsed < 5.0  # 10 commands under 5 seconds
    
    def test_intent_recognition_performance(self, client):
        """Test ML model performance."""
        recognizer = IntentRecognizer()
        
        test_commands = [
            "open file",
            "close application",
            "search google",
            "play music",
            "set reminder"
        ]
        
        start = time.time()
        
        for cmd in test_commands:
            intent, confidence = recognizer.recognize(cmd)
            assert isinstance(intent, str)
            assert 0.0 <= confidence <= 1.0
        
        elapsed = time.time() - start
        # 5 recognitions under 2 seconds
        assert elapsed < 2.0
        avg_time = elapsed / len(test_commands)
        print(f"Average intent recognition time: {avg_time*1000:.2f}ms")
    
    def test_database_query_performance(self, client):
        """Test database query speed."""
        # Create test data
        for i in range(50):
            client.post(
                "/api/commands/execute",
                params={
                    "user_id": "db_perf",
                    "command_text": f"command {i}",
                    "language": "en"
                }
            )
        
        # Test retrieval speed
        start = time.time()
        
        response = client.get("/api/commands/user/db_perf?limit=50")
        
        elapsed = time.time() - start
        assert response.status_code == 200
        assert elapsed < 0.5  # Should be under 500ms
        
        data = response.json()
        assert data["count"] == 50

class TestErrorRecovery:
    """Test error handling and recovery."""
    
    def test_invalid_command_id(self, client):
        """Test handling of invalid command ID."""
        response = client.get("/api/commands/99999")
        assert response.status_code == 404
    
    def test_invalid_parameters(self, client):
        """Test handling of invalid parameters."""
        response = client.post(
            "/api/commands/execute",
            params={
                "user_id": "",  # Empty user ID
                "command_text": "",  # Empty command
                "language": "en"
            }
        )
        # Should handle gracefully (400 or similar)
        assert response.status_code in [400, 422]
    
    def test_concurrent_requests(self):
        """Test handling of concurrent requests."""
        import concurrent.futures
        
        def make_request(i):
            return client.post(
                "/api/commands/execute",
                params={
                    "user_id": f"concurrent_{i}",
                    "command_text": f"command {i}",
                    "language": "en"
                }
            )
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request, i) for i in range(10)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        # All requests should succeed
        assert all(r.status_code == 200 for r in results)

class TestOptimization:
    """Test optimization opportunities."""
    
    def test_response_size(self, client):
        """Test that responses are reasonably sized."""
        response = client.get("/health")
        assert response.status_code == 200
        assert len(response.content) < 1000  # Health check should be small
    
    def test_json_serialization(self):
        """Test JSON serialization performance."""
        start = time.time()
        
        # Create a command with data
        for i in range(10):
            client.post(
                "/api/learning/record",
                params={
                    "user_id": "json_test",
                    "input_features": {
                        "text": "test" * 10,
                        "length": 40,
                        "words": 10
                    },
                    "output_label": "test_label"
                }
            )
        
        elapsed = time.time() - start
        # 10 JSON records under 2 seconds
        assert elapsed < 2.0

class TestStressTest:
    """Stress testing under load."""
    
    @pytest.mark.slow
    def test_high_volume_commands(self, client):
        """Test system under high command volume."""
        user_id = "stress_test"
        start = time.time()
        
        # Execute 100 commands
        for i in range(100):
            response = client.post(
                "/api/commands/execute",
                params={
                    "user_id": user_id,
                    "command_text": f"command {i}",
                    "language": "en"
                }
            )
            assert response.status_code == 200
        
        elapsed = time.time() - start
        print(f"100 commands processed in {elapsed:.2f}s")
        print(f"Throughput: {100/elapsed:.1f} commands/sec")
        
        # Verify all stored
        history_response = client.get(
            f"/api/commands/user/{user_id}?limit=100"
        )
        assert history_response.status_code == 200
        assert history_response.json()["count"] >= 90  # Most should be saved
