"""
SQLAlchemy database models for the AI Assistant.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from src.database import Base

class Command(Base):
    """Model for storing executed commands."""
    __tablename__ = "commands"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="default_user")
    command_text = Column(Text, nullable=False)
    language = Column(String, default="en")
    intent = Column(String, index=True)
    confidence = Column(Float, default=0.0)
    executed = Column(Boolean, default=False)
    result = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    execution_time = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    logs = relationship("Log", back_populates="command", cascade="all, delete-orphan")
    learning_data = relationship("LearningData", back_populates="command", cascade="all, delete-orphan")

class Log(Base):
    """Model for activity logging."""
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)
    command_id = Column(Integer, ForeignKey("commands.id"), nullable=True)
    user_id = Column(String, index=True, default="default_user")
    action_type = Column(String, index=True)  # e.g., "command_executed", "setting_changed", "error"
    details = Column(JSON, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    command = relationship("Command", back_populates="logs")

class UserPreference(Base):
    """Model for user preferences and settings."""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, default="default_user")
    preferred_language = Column(String, default="en")
    enable_voice = Column(Boolean, default=True)
    enable_notifications = Column(Boolean, default=True)
    automation_mode = Column(String, default="offline")  # "online" or "offline"
    theme = Column(String, default="cyberpunk")
    voice_speed = Column(Float, default=1.0)
    voice_volume = Column(Float, default=0.8)
    tts_engine = Column(String, default="pyttsx3")
    settings_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class LearningData(Base):
    """Model for machine learning training data."""
    __tablename__ = "learning_data"
    
    id = Column(Integer, primary_key=True, index=True)
    command_id = Column(Integer, ForeignKey("commands.id"), nullable=True)
    user_id = Column(String, index=True, default="default_user")
    input_features = Column(JSON, nullable=False)  # Extracted features
    output_label = Column(String, nullable=False)  # Expected output/intent
    feedback_score = Column(Float, nullable=True)  # User feedback: -1 to 1
    pattern_detected = Column(String, nullable=True)  # Detected pattern
    suggestion = Column(Text, nullable=True)  # Suggested automation
    accepted = Column(Boolean, default=False)  # User accepted suggestion
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    command = relationship("Command", back_populates="learning_data")

class Automation(Base):
    """Model for automation rules."""
    __tablename__ = "automations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="default_user")
    name = Column(String, nullable=False)
    trigger_command = Column(String, nullable=False)
    trigger_pattern = Column(String, nullable=True)  # Regex pattern
    action_script = Column(Text, nullable=False)  # Script to execute
    enabled = Column(Boolean, default=True)
    execute_count = Column(Integer, default=0)
    last_executed = Column(DateTime, nullable=True)
    requires_confirmation = Column(Boolean, default=True)
    platform = Column(String, default="windows")  # "windows" or "linux"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Permission(Base):
    """Model for user permissions and access control."""
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="default_user")
    resource = Column(String, nullable=False)  # e.g., "file_system", "system_commands"
    action = Column(String, nullable=False)  # e.g., "read", "write", "execute"
    granted = Column(Boolean, default=False)
    expiry_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class VoiceLog(Base):
    """Model for voice input/output history."""
    __tablename__ = "voice_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="default_user")
    command_id = Column(Integer, ForeignKey("commands.id"), nullable=True)
    voice_input_text = Column(Text, nullable=True)
    voice_input_language = Column(String, nullable=True)
    voice_output_text = Column(Text, nullable=True)
    voice_output_language = Column(String, nullable=True)
    audio_file_path = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    duration = Column(Float, nullable=True)  # Duration in seconds
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    command = relationship("Command", foreign_keys=[command_id])
