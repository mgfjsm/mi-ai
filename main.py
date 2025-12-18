#!/usr/bin/env python3
"""
Main entry point for AI Assistant application.
Supports both backend API server and desktop UI.
"""

import argparse
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from configs.settings import settings
from loguru import logger

def setup_logging():
    """Setup logging."""
    logger.remove()
    logger.add(
        settings.logs_path / "assistant.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.LOG_LEVEL
    )
    logger.add(sys.stderr, level=settings.LOG_LEVEL)

def run_api_server(host: str = "127.0.0.1", port: int = 8000, reload: bool = True):
    """Run FastAPI backend server."""
    logger.info(f"Starting API server on {host}:{port}")
    
    import uvicorn
    from src.app import app
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=reload,
        log_level=settings.LOG_LEVEL.lower()
    )

def run_desktop_ui():
    """Run PyQt6 desktop UI."""
    logger.info("Starting desktop UI")
    
    try:
        from ui.main_window import MainWindow
        from PyQt6.QtWidgets import QApplication
        
        app = QApplication(sys.argv)
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
    except ImportError as e:
        logger.error(f"UI module not found: {e}")
        logger.info("Please ensure PyQt6 is installed")
        sys.exit(1)

def run_hybrid_mode():
    """Run both API server and desktop UI."""
    logger.warning("Hybrid mode disabled on Windows due to UI framework issues")
    logger.info("Running API server only")
    run_api_server(reload=False)

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description=f"{settings.APP_NAME} - AI Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run API server only
  python main.py --mode api --port 8000
  
  # Run desktop UI only
  python main.py --mode ui
  
  # Run both API and UI (hybrid)
  python main.py --mode hybrid
        """
    )
    
    parser.add_argument(
        "--mode",
        choices=["api", "ui", "hybrid"],
        default="api",
        help="Run mode (default: api)"
    )
    
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="API server host (default: 127.0.0.1)"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="API server port (default: 8000)"
    )
    
    parser.add_argument(
        "--environment",
        choices=["development", "production", "testing"],
        default="development",
        help="Environment (default: development)"
    )
    
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run in offline mode"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode"
    )
    
    parser.add_argument(
        "--no-reload",
        action="store_true",
        help="Disable auto-reload for API server"
    )
    
    parser.add_argument(
        "--initialize-db",
        action="store_true",
        help="Initialize database and exit"
    )
    
    args = parser.parse_args()
    
    # Setup logging first
    setup_logging()
    
    logger.info(f"Initializing {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {args.environment}")
    logger.info(f"Platform: {settings.CURRENT_PLATFORM.value}")
    
    # Handle database initialization
    if args.initialize_db:
        logger.info("Initializing database...")
        from src.database import init_db
        init_db()
        logger.info("Database initialized successfully")
        return
    
    # Run selected mode
    try:
        if args.mode == "api":
            run_api_server(
                host=args.host,
                port=args.port,
                reload=not args.no_reload
            )
        elif args.mode == "ui":
            run_desktop_ui()
        elif args.mode == "hybrid":
            run_hybrid_mode()
    except KeyboardInterrupt:
        logger.info("Shutdown requested by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
