# Quick Start Guide

## Installation

### Prerequisites
- Python 3.11+
- Windows or Linux
- Virtual Environment (recommended)

### Step 1: Clone and Setup
```bash
cd e:\Mi-AI
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### Step 4: Initialize Database
```bash
python main.py --initialize-db
```

## Running the Application

### Option 1: API Server Only
```bash
python main.py --mode api --port 8000
```
Server will run on `http://127.0.0.1:8000`

### Option 2: Desktop UI Only
```bash
python main.py --mode ui
```

### Option 3: Hybrid Mode (API + UI)
```bash
python main.py --mode hybrid
```

## API Endpoints

### Health Check
```bash
GET /health
```

### Execute Command
```bash
POST /api/commands/execute?user_id=default_user&command_text=hello&language=en
```

### Get Command History
```bash
GET /api/commands/user/default_user
```

### Detect Patterns
```bash
GET /api/learning/patterns/default_user
```

### Get Learning Stats
```bash
GET /api/learning/stats/default_user
```

### Create Automation
```bash
POST /api/automations/create
Body: {
  "user_id": "default_user",
  "name": "Open Browser",
  "trigger_command": "open browser",
  "action_script": "start chrome.exe"
}
```

## UI Navigation

### Main Window
- **Command Input**: Enter commands in text field
- **Language**: Select en/hi/hinglish
- **Mode**: Choose offline/online
- **EXECUTE**: Run command
- **VOICE INPUT**: Voice command (coming soon)
- **SETTINGS**: Configure preferences
- **AUTOMATIONS**: Manage automation rules

### Tabs
- **OUTPUT**: Command results
- **HISTORY**: Command history
- **LEARNING**: Pattern suggestions

## Configuration

### Key Settings in .env
- `ENVIRONMENT`: development/production
- `DEFAULT_MODE`: offline/online
- `API_PORT`: Server port
- `LANGUAGE_CODE`: Default language
- `ENABLE_LEARNING`: Enable ML training

## Development

### Run Tests
```bash
pytest tests/
```

### Code Quality
```bash
black src/
flake8 src/
mypy src/
```

### API Documentation
```
http://127.0.0.1:8000/docs
```

## Troubleshooting

### Database Errors
```bash
rm databases/assistant.db
python main.py --initialize-db
```

### API Connection Issues
- Check if server is running: `python main.py --mode api`
- Verify port: `netstat -an | findstr 8000`

### Import Errors
```bash
pip install -r requirements.txt --upgrade
```

## Next Steps

1. Configure API keys in .env (OpenAI, etc.)
2. Train ML models with custom data
3. Set up automation rules
4. Create custom voice commands
5. Deploy to production

## Support

See `docs/ARCHITECTURE.md` for detailed system design
