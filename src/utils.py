"""Utility functions and helpers."""

from typing import Any, Dict, List
from datetime import datetime
import json
import hashlib
from pathlib import Path
from loguru import logger

class Utils:
    """Utility functions."""
    
    @staticmethod
    def ensure_directory(path: Path) -> Path:
        """Ensure directory exists."""
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def safe_json(obj: Any) -> str:
        """Safely serialize object to JSON."""
        try:
            return json.dumps(obj, default=str)
        except Exception as e:
            logger.error(f"Error serializing to JSON: {e}")
            return "{}"
    
    @staticmethod
    def hash_string(text: str) -> str:
        """Hash string using SHA-256."""
        return hashlib.sha256(text.encode()).hexdigest()
    
    @staticmethod
    def format_timestamp(dt: datetime = None) -> str:
        """Format datetime to ISO string."""
        if dt is None:
            dt = datetime.utcnow()
        return dt.isoformat()
    
    @staticmethod
    def parse_command(text: str) -> Dict:
        """Parse command text into components."""
        parts = text.split()
        return {
            "raw": text,
            "command": parts[0] if parts else "",
            "args": parts[1:] if len(parts) > 1 else [],
            "full_args": " ".join(parts[1:]) if len(parts) > 1 else ""
        }
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 100) -> str:
        """Truncate text with ellipsis."""
        if len(text) <= max_length:
            return text
        return text[:max_length-3] + "..."
    
    @staticmethod
    def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
        """Merge two dictionaries recursively."""
        result = dict1.copy()
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = Utils.merge_dicts(result[key], value)
            else:
                result[key] = value
        return result

class ValidationUtils:
    """Validation utilities."""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email address."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_command_text(text: str) -> bool:
        """Validate command text."""
        if not text or len(text.strip()) == 0:
            return False
        if len(text) > 1000:
            return False
        return True
    
    @staticmethod
    def validate_automation_script(script: str) -> bool:
        """Validate automation script for safety."""
        dangerous_patterns = [
            "rm -rf /",
            "format c:",
            "DROP DATABASE",
            "del /s /q C:",
        ]
        
        script_lower = script.lower()
        for pattern in dangerous_patterns:
            if pattern.lower() in script_lower:
                return False
        return True

class Logger:
    """Custom logging utilities."""
    
    @staticmethod
    def log_command_execution(command_id: int, status: str, details: str = None):
        """Log command execution."""
        message = f"Command {command_id}: {status}"
        if details:
            message += f" - {details}"
        logger.info(message)
    
    @staticmethod
    def log_error(error_type: str, details: str):
        """Log error."""
        logger.error(f"{error_type}: {details}")
    
    @staticmethod
    def log_security_event(event: str, user_id: str = None):
        """Log security event."""
        message = f"Security: {event}"
        if user_id:
            message += f" (User: {user_id})"
        logger.warning(message)
