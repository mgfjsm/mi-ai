"""
System automation and execution service.
"""

import subprocess
import platform
import re
from typing import Optional, List, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from src.models import Automation, Permission
from loguru import logger

class AutomationService:
    """Service for managing and executing system automation."""
    
    def __init__(self, db: Session):
        """Initialize service with database session."""
        self.db = db
        self.current_platform = platform.system().lower()
    
    def check_permission(
        self,
        user_id: str,
        resource: str,
        action: str
    ) -> bool:
        """Check if user has permission for action."""
        try:
            permission = self.db.query(Permission).filter(
                Permission.user_id == user_id,
                Permission.resource == resource,
                Permission.action == action,
                Permission.granted == True
            ).first()
            
            if permission and permission.expiry_date:
                if permission.expiry_date < datetime.utcnow():
                    logger.warning(f"Permission expired for {user_id}")
                    return False
            
            return permission is not None
        except Exception as e:
            logger.error(f"Error checking permission: {e}")
            return False
    
    def create_automation(
        self,
        user_id: str,
        name: str,
        trigger_command: str,
        action_script: str,
        platform_target: str = "windows",
        requires_confirmation: bool = True
    ) -> Automation:
        """Create new automation rule."""
        try:
            # Check permission
            if not self.check_permission(user_id, "system_commands", "execute"):
                raise PermissionError(f"User {user_id} lacks automation permissions")
            
            automation = Automation(
                user_id=user_id,
                name=name,
                trigger_command=trigger_command,
                action_script=action_script,
                platform=platform_target,
                requires_confirmation=requires_confirmation
            )
            self.db.add(automation)
            self.db.commit()
            self.db.refresh(automation)
            logger.info(f"Automation created: {automation.id} - {name}")
            return automation
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating automation: {e}")
            raise
    
    def execute_automation(
        self,
        automation_id: int,
        user_id: str,
        force: bool = False
    ) -> Dict:
        """Execute automation rule."""
        try:
            automation = self.db.query(Automation).filter(
                Automation.id == automation_id
            ).first()
            
            if not automation:
                raise ValueError(f"Automation {automation_id} not found")
            
            if automation.user_id != user_id:
                raise PermissionError("Unauthorized to execute this automation")
            
            if not automation.enabled:
                return {"success": False, "error": "Automation is disabled"}
            
            # Check platform compatibility
            if automation.platform != self.current_platform and not force:
                return {
                    "success": False,
                    "error": f"Automation is for {automation.platform}, current platform is {self.current_platform}"
                }
            
            # Check permission
            if not self.check_permission(user_id, "system_commands", "execute"):
                raise PermissionError(f"User {user_id} lacks execution permissions")
            
            # Execute script
            result = self._execute_script(automation.action_script)
            
            # Update automation
            automation.execute_count += 1
            automation.last_executed = datetime.utcnow()
            self.db.commit()
            
            logger.info(f"Automation executed: {automation_id}")
            return {
                "success": result["success"],
                "output": result.get("output", ""),
                "error": result.get("error", "")
            }
        except Exception as e:
            logger.error(f"Error executing automation: {e}")
            return {"success": False, "error": str(e)}
    
    def _execute_script(self, script: str) -> Dict:
        """Execute system script with safety checks."""
        try:
            # Basic validation: check for dangerous commands
            dangerous_patterns = [
                r"rm\s+-rf\s+/",
                r"format\s+C:",
                r"del\s+/s\s+/q\s+C:",
                r"DROP\s+DATABASE",
                r"DROP\s+TABLE"
            ]
            
            for pattern in dangerous_patterns:
                if re.search(pattern, script, re.IGNORECASE):
                    return {
                        "success": False,
                        "error": "Script contains potentially dangerous commands"
                    }
            
            # Execute with timeout
            result = subprocess.run(
                script,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr if result.returncode != 0 else ""
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Script execution timed out"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_automations(self, user_id: str) -> List[Automation]:
        """Get user's automations."""
        return self.db.query(Automation).filter(
            Automation.user_id == user_id
        ).all()
    
    def disable_automation(self, automation_id: int, user_id: str) -> Automation:
        """Disable automation."""
        try:
            automation = self.db.query(Automation).filter(
                Automation.id == automation_id
            ).first()
            
            if not automation:
                raise ValueError(f"Automation {automation_id} not found")
            
            if automation.user_id != user_id:
                raise PermissionError("Unauthorized")
            
            automation.enabled = False
            automation.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(automation)
            logger.info(f"Automation disabled: {automation_id}")
            return automation
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error disabling automation: {e}")
            raise
    
    def grant_permission(
        self,
        user_id: str,
        resource: str,
        action: str
    ) -> Permission:
        """Grant permission to user."""
        try:
            permission = Permission(
                user_id=user_id,
                resource=resource,
                action=action,
                granted=True
            )
            self.db.add(permission)
            self.db.commit()
            self.db.refresh(permission)
            logger.info(f"Permission granted: {user_id} - {resource}:{action}")
            return permission
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error granting permission: {e}")
            raise
