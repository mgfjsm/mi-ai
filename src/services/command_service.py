"""
Command service for processing and executing user commands.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from src.models import Command, Log
from loguru import logger

class CommandService:
    """Service for managing commands."""
    
    def __init__(self, db: Session):
        """Initialize service with database session."""
        self.db = db
    
    def create_command(
        self,
        user_id: str,
        command_text: str,
        language: str = "en",
        intent: str = None,
        confidence: float = 0.0
    ) -> Command:
        """Create a new command record."""
        try:
            command = Command(
                user_id=user_id,
                command_text=command_text,
                language=language,
                intent=intent,
                confidence=confidence
            )
            self.db.add(command)
            self.db.commit()
            self.db.refresh(command)
            logger.info(f"Command created: {command.id} - {command_text}")
            return command
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating command: {e}")
            raise
    
    def get_command(self, command_id: int) -> Optional[Command]:
        """Get command by ID."""
        return self.db.query(Command).filter(Command.id == command_id).first()
    
    def get_user_commands(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> List[Command]:
        """Get user's commands."""
        return self.db.query(Command).filter(
            Command.user_id == user_id
        ).order_by(Command.created_at.desc()).offset(offset).limit(limit).all()
    
    def execute_command(
        self,
        command_id: int,
        result: str = None,
        error_message: str = None,
        execution_time: float = None
    ) -> Command:
        """Mark command as executed with result."""
        try:
            command = self.get_command(command_id)
            if not command:
                raise ValueError(f"Command {command_id} not found")
            
            command.executed = True
            command.result = result
            command.error_message = error_message
            command.execution_time = execution_time
            command.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(command)
            logger.info(f"Command executed: {command_id}")
            return command
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error executing command: {e}")
            raise
    
    def log_action(
        self,
        user_id: str,
        action_type: str,
        command_id: int = None,
        details: dict = None
    ) -> Log:
        """Log user action."""
        try:
            log = Log(
                user_id=user_id,
                action_type=action_type,
                command_id=command_id,
                details=details
            )
            self.db.add(log)
            self.db.commit()
            self.db.refresh(log)
            return log
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error logging action: {e}")
            raise
    
    def get_command_history(
        self,
        user_id: str,
        action_type: str = None,
        limit: int = 100
    ) -> List[Log]:
        """Get command history/logs."""
        query = self.db.query(Log).filter(Log.user_id == user_id)
        if action_type:
            query = query.filter(Log.action_type == action_type)
        return query.order_by(Log.created_at.desc()).limit(limit).all()
