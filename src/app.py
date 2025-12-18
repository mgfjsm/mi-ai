"""
Main FastAPI application for AI Assistant backend.
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
from configs.settings import settings
from src.database import get_db, init_db
from src.services.command_service import CommandService
from src.services.learning_service import LearningService
from src.services.automation_service import AutomationService
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(
    settings.logs_path / "assistant.log",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level=settings.LOG_LEVEL
)
logger.add(sys.stderr, level=settings.LOG_LEVEL)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered multilingual assistant with offline and online support"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# ============= Health Check Endpoints =============

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "mode": settings.DEFAULT_MODE.value,
        "platform": settings.CURRENT_PLATFORM.value
    }

@app.get("/status")
async def status(db: Session = Depends(get_db)):
    """Get application status with statistics."""
    try:
        # Get basic stats from database
        from src.models import Command
        total_commands = db.query(Command).count()
        
        return {
            "status": "running",
            "environment": settings.ENVIRONMENT.value,
            "debug": settings.DEBUG,
            "total_commands": total_commands,
            "database": "connected",
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return {"status": "error", "details": str(e)}

# ============= Command Endpoints =============

@app.post("/api/commands/execute")
async def execute_command(
    user_id: str,
    command_text: str,
    language: str = "en",
    db: Session = Depends(get_db)
):
    """Execute a command."""
    try:
        service = CommandService(db)
        command = service.create_command(
            user_id=user_id,
            command_text=command_text,
            language=language
        )
        return {"success": True, "command_id": command.id}
    except Exception as e:
        logger.error(f"Error executing command: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/commands/{command_id}")
async def get_command(command_id: int, db: Session = Depends(get_db)):
    """Get command details."""
    try:
        service = CommandService(db)
        command = service.get_command(command_id)
        if not command:
            raise HTTPException(status_code=404, detail="Command not found")
        
        return {
            "id": command.id,
            "command_text": command.command_text,
            "language": command.language,
            "intent": command.intent,
            "executed": command.executed,
            "result": command.result,
            "created_at": command.created_at
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting command: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/commands/user/{user_id}")
async def get_user_commands(user_id: str, limit: int = 50, db: Session = Depends(get_db)):
    """Get user's commands."""
    try:
        service = CommandService(db)
        commands = service.get_user_commands(user_id, limit=limit)
        return {
            "user_id": user_id,
            "count": len(commands),
            "commands": [
                {
                    "id": cmd.id,
                    "command_text": cmd.command_text,
                    "intent": cmd.intent,
                    "executed": cmd.executed,
                    "created_at": cmd.created_at
                }
                for cmd in commands
            ]
        }
    except Exception as e:
        logger.error(f"Error getting user commands: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# ============= Learning Endpoints =============

@app.post("/api/learning/record")
async def record_learning(
    user_id: str,
    input_features: dict,
    output_label: str,
    command_id: int = None,
    db: Session = Depends(get_db)
):
    """Record learning data."""
    try:
        service = LearningService(db)
        data = service.record_learning_data(
            user_id=user_id,
            input_features=input_features,
            output_label=output_label,
            command_id=command_id
        )
        return {"success": True, "learning_id": data.id}
    except Exception as e:
        logger.error(f"Error recording learning data: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/learning/patterns/{user_id}")
async def detect_patterns(user_id: str, db: Session = Depends(get_db)):
    """Detect usage patterns."""
    try:
        service = LearningService(db)
        patterns = service.detect_patterns(user_id)
        return {
            "user_id": user_id,
            "patterns_count": len(patterns),
            "patterns": patterns
        }
    except Exception as e:
        logger.error(f"Error detecting patterns: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/learning/stats/{user_id}")
async def get_learning_stats(user_id: str, db: Session = Depends(get_db)):
    """Get learning statistics."""
    try:
        service = LearningService(db)
        stats = service.get_learning_statistics(user_id)
        return stats
    except Exception as e:
        logger.error(f"Error getting learning stats: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# ============= Automation Endpoints =============

@app.post("/api/automations/create")
async def create_automation(
    user_id: str,
    name: str,
    trigger_command: str,
    action_script: str,
    platform_target: str = "windows",
    db: Session = Depends(get_db)
):
    """Create automation rule."""
    try:
        service = AutomationService(db)
        automation = service.create_automation(
            user_id=user_id,
            name=name,
            trigger_command=trigger_command,
            action_script=action_script,
            platform_target=platform_target
        )
        return {"success": True, "automation_id": automation.id}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating automation: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/automations/{automation_id}/execute")
async def execute_automation(
    automation_id: int,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Execute automation rule."""
    try:
        service = AutomationService(db)
        result = service.execute_automation(automation_id, user_id)
        return result
    except Exception as e:
        logger.error(f"Error executing automation: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/automations/{user_id}")
async def get_automations(user_id: str, db: Session = Depends(get_db)):
    """Get user's automations."""
    try:
        service = AutomationService(db)
        automations = service.get_automations(user_id)
        return {
            "user_id": user_id,
            "count": len(automations),
            "automations": [
                {
                    "id": auto.id,
                    "name": auto.name,
                    "trigger_command": auto.trigger_command,
                    "enabled": auto.enabled,
                    "execute_count": auto.execute_count
                }
                for auto in automations
            ]
        }
    except Exception as e:
        logger.error(f"Error getting automations: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# ============= Error Handlers =============

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

# ============= Startup and Shutdown =============

@app.on_event("startup")
async def startup():
    """Initialize on startup."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT.value}")
    logger.info(f"Mode: {settings.DEFAULT_MODE.value}")
    logger.info(f"Platform: {settings.CURRENT_PLATFORM.value}")

@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown."""
    logger.info("Shutting down application")
