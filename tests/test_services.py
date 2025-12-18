"""Unit tests for services."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database import Base
from src.models import Command, Log, LearningData
from src.services.command_service import CommandService
from src.services.learning_service import LearningService

# Create test database
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///test.db"
engine = create_engine(TEST_SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    """Create test database."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)

class TestCommandService:
    """Test command service."""
    
    def test_create_command(self, db):
        """Test creating a command."""
        service = CommandService(db)
        command = service.create_command(
            user_id="test_user",
            command_text="hello world",
            language="en"
        )
        assert command.id is not None
        assert command.command_text == "hello world"
        assert command.user_id == "test_user"
    
    def test_get_command(self, db):
        """Test getting a command."""
        service = CommandService(db)
        command = service.create_command(
            user_id="test_user",
            command_text="test",
            language="en"
        )
        retrieved = service.get_command(command.id)
        assert retrieved.id == command.id
        assert retrieved.command_text == "test"
    
    def test_execute_command(self, db):
        """Test executing a command."""
        service = CommandService(db)
        command = service.create_command(
            user_id="test_user",
            command_text="test",
            language="en"
        )
        executed = service.execute_command(
            command.id,
            result="success",
            execution_time=0.5
        )
        assert executed.executed is True
        assert executed.result == "success"
    
    def test_log_action(self, db):
        """Test logging action."""
        service = CommandService(db)
        log = service.log_action(
            user_id="test_user",
            action_type="command_executed",
            details={"command": "test"}
        )
        assert log.id is not None
        assert log.action_type == "command_executed"

class TestLearningService:
    """Test learning service."""
    
    def test_record_learning_data(self, db):
        """Test recording learning data."""
        service = LearningService(db)
        data = service.record_learning_data(
            user_id="test_user",
            input_features={"text": "hello"},
            output_label="greeting"
        )
        assert data.id is not None
        assert data.output_label == "greeting"
    
    def test_detect_patterns(self, db):
        """Test pattern detection."""
        service = CommandService(db)
        learning_service = LearningService(db)
        
        # Create multiple commands
        for i in range(5):
            service.create_command(
                user_id="test_user",
                command_text=f"open file {i}",
                intent="file_operation"
            )
        
        patterns = learning_service.detect_patterns("test_user")
        assert len(patterns) > 0
    
    def test_get_statistics(self, db):
        """Test getting statistics."""
        service = CommandService(db)
        learning_service = LearningService(db)
        
        # Create some commands
        for i in range(3):
            service.create_command(
                user_id="test_user",
                command_text=f"command {i}",
                language="en"
            )
        
        stats = learning_service.get_learning_statistics("test_user")
        assert stats["total_commands"] == 3
