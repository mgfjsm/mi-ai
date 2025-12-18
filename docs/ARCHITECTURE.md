# AI Assistant Architecture

## Overview
A Python-based multilingual AI assistant with offline/online modes, desktop UI, and self-learning capabilities.

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      PyQt6 Desktop UI                    │
│             (Cyberpunk-themed Interface)                │
└────────────────────────┬────────────────────────────────┘
                         │
                    HTTP/REST
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Backend                       │
│  ┌──────────────────────────────────────────────────┐   │
│  │  API Routes:                                     │   │
│  │  - /api/commands/execute                        │   │
│  │  - /api/learning/patterns                       │   │
│  │  - /api/automations                             │   │
│  │  - /health, /status                             │   │
│  └──────────────────────────────────────────────────┘   │
└────────────┬────────────────────────────────────────────┘
             │
    ┌────────┴────────┐
    │                 │
    ▼                 ▼
┌─────────────┐   ┌──────────────────┐
│   Services  │   │  LangChain/ML    │
├─────────────┤   ├──────────────────┤
│ Commands    │   │ Intent Recog.    │
│ Learning    │   │ Pattern Detect.  │
│ Automation  │   │ Behavior Analy.  │
└──────┬──────┘   └────────┬─────────┘
       │                   │
       └───────┬───────────┘
               │
               ▼
        ┌──────────────────┐
        │  SQLite/Postgres │
        │    Database      │
        └──────────────────┘

Other Components:
- Speech Processing (STT/TTS): Vosk, Whisper, pyttsx3
- Language Detection: langdetect
- Security: Role-based access control, encryption
- Logging: loguru with audit trails
```

## Module Structure

```
mi-ai/
├── configs/
│   ├── __init__.py
│   └── settings.py          # Configuration management
├── src/
│   ├── __init__.py
│   ├── app.py               # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── utils.py             # Utility functions
│   ├── services/
│   │   ├── __init__.py
│   │   ├── command_service.py
│   │   ├── learning_service.py
│   │   └── automation_service.py
│   ├── speech/
│   │   ├── __init__.py
│   │   └── processor.py     # STT/TTS
│   └── ml/
│       ├── __init__.py
│       └── models.py        # ML models
├── ui/
│   ├── __init__.py
│   └── main_window.py       # PyQt6 UI
├── databases/               # SQLite database
├── models/                  # ML models (trained)
├── logs/                    # Application logs
├── tests/                   # Unit/integration tests
├── main.py                  # Entry point
├── requirements.txt         # Dependencies
└── .env.example            # Environment template
```

## Data Flow

### Command Execution Flow
1. User input → UI command input
2. UI sends HTTP POST to `/api/commands/execute`
3. FastAPI creates Command record in database
4. ML model recognizes intent
5. Service executes command (with permissions check)
6. Result stored in database
7. Response sent back to UI

### Learning Flow
1. Command executed with result
2. LearningService analyzes command
3. Patterns detected from history
4. Suggestions created for automation
5. User feedback recorded
6. ML models updated (if enabled)

### Automation Flow
1. User defines automation rule
2. Trigger pattern and action script stored
3. Permission check when executing
4. Script validated for safety
5. Execution with error handling
6. Audit trail created

## Database Schema

### Key Tables
- **commands**: Executed commands with results
- **learning_data**: ML training data with feedback
- **automations**: User-defined automation rules
- **permissions**: User access control
- **voice_logs**: Voice I/O history
- **logs**: Activity audit trails
- **user_preferences**: Settings and preferences

## Security

### Access Control
- Role-based permission system
- Permission expiry dates
- Dangerous command filtering
- Script validation before execution

### Encryption
- API secret key for tokens
- Sensitive data encryption
- Secure credential storage

### Audit Trail
- All actions logged
- User attribution
- Timestamp recording
- Error tracking

## Offline/Online Modes

### Offline Mode
- Local ML models
- Vosk for STT
- pyttsx3 for TTS
- SQLite database
- No internet required

### Online Mode
- Cloud LLMs (OpenAI)
- Whisper API for STT
- Cloud TTS options
- PostgreSQL support
- Model updates available

## Performance Considerations

- ML models cached in memory
- Database connection pooling
- Async/await for I/O operations
- Lazy loading of heavy models
- Caching of frequent patterns

## Scalability

- Modular service architecture
- Pluggable backends (online/offline)
- Database abstraction (SQLite/Postgres)
- Horizontal scaling ready (stateless API)
- Event-driven learning system
