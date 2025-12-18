"""
Machine learning and self-improvement service.
"""

from typing import Optional, List, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from src.models import LearningData, Automation, Command
from loguru import logger
import json

class LearningService:
    """Service for ML and pattern learning."""
    
    def __init__(self, db: Session):
        """Initialize service with database session."""
        self.db = db
    
    def record_learning_data(
        self,
        user_id: str,
        input_features: Dict,
        output_label: str,
        command_id: int = None,
        feedback_score: float = None
    ) -> LearningData:
        """Record training data for ML."""
        try:
            learning_data = LearningData(
                user_id=user_id,
                input_features=input_features,
                output_label=output_label,
                command_id=command_id,
                feedback_score=feedback_score
            )
            self.db.add(learning_data)
            self.db.commit()
            self.db.refresh(learning_data)
            logger.info(f"Learning data recorded for user {user_id}")
            return learning_data
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error recording learning data: {e}")
            raise
    
    def detect_patterns(self, user_id: str, limit: int = 100) -> List[Dict]:
        """Detect usage patterns from command history."""
        try:
            commands = self.db.query(Command).filter(
                Command.user_id == user_id
            ).order_by(Command.created_at.desc()).limit(limit).all()
            
            patterns = {}
            for command in commands:
                intent = command.intent or "unknown"
                patterns[intent] = patterns.get(intent, 0) + 1
            
            # Filter frequently occurring intents
            frequent_patterns = [
                {"intent": intent, "count": count}
                for intent, count in patterns.items()
                if count >= 3  # Threshold for pattern detection
            ]
            
            logger.info(f"Detected {len(frequent_patterns)} patterns for user {user_id}")
            return sorted(frequent_patterns, key=lambda x: x["count"], reverse=True)
        except Exception as e:
            logger.error(f"Error detecting patterns: {e}")
            return []
    
    def suggest_automation(
        self,
        user_id: str,
        pattern: str
    ) -> Optional[str]:
        """Suggest automation for detected pattern."""
        try:
            patterns = self.detect_patterns(user_id)
            for p in patterns:
                if p["intent"] == pattern and p["count"] >= 3:
                    suggestion = f"Automate {pattern} command"
                    logger.info(f"Automation suggested: {suggestion}")
                    return suggestion
            return None
        except Exception as e:
            logger.error(f"Error suggesting automation: {e}")
            return None
    
    def record_feedback(
        self,
        learning_data_id: int,
        feedback_score: float
    ) -> LearningData:
        """Record user feedback on suggestions."""
        try:
            data = self.db.query(LearningData).filter(
                LearningData.id == learning_data_id
            ).first()
            
            if not data:
                raise ValueError(f"Learning data {learning_data_id} not found")
            
            data.feedback_score = feedback_score
            data.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(data)
            logger.info(f"Feedback recorded: {feedback_score}")
            return data
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error recording feedback: {e}")
            raise
    
    def get_learning_statistics(self, user_id: str) -> Dict:
        """Get learning statistics for user."""
        try:
            total_commands = self.db.query(Command).filter(
                Command.user_id == user_id
            ).count()
            
            executed_commands = self.db.query(Command).filter(
                Command.user_id == user_id,
                Command.executed == True
            ).count()
            
            learning_records = self.db.query(LearningData).filter(
                LearningData.user_id == user_id
            ).count()
            
            patterns = self.detect_patterns(user_id)
            
            return {
                "total_commands": total_commands,
                "executed_commands": executed_commands,
                "learning_records": learning_records,
                "patterns_detected": len(patterns),
                "execution_rate": (executed_commands / total_commands * 100) if total_commands > 0 else 0
            }
        except Exception as e:
            logger.error(f"Error getting learning statistics: {e}")
            return {}
    
    def accept_suggestion(
        self,
        learning_data_id: int,
        create_automation: bool = False
    ) -> LearningData:
        """Accept automation suggestion."""
        try:
            data = self.db.query(LearningData).filter(
                LearningData.id == learning_data_id
            ).first()
            
            if not data:
                raise ValueError(f"Learning data {learning_data_id} not found")
            
            data.accepted = True
            data.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(data)
            
            logger.info(f"Suggestion accepted: {learning_data_id}")
            return data
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error accepting suggestion: {e}")
            raise
