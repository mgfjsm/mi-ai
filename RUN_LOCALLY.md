# Running Locally - Step by Step

## Prerequisites ✅
- Windows 10+ or Linux
- Python 3.11+
- 500MB disk space
- Administrator rights (optional, for system automation)

---

## Step 1: Setup Environment (5 minutes)

```powershell
# Navigate to project
cd e:\Mi-AI

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python main.py --initialize-db
```

**Expected Output:**
```
Initializing database...
Database initialized successfully
```

---

## Step 2: Run Tests (2 minutes)

### Quick Test
```powershell
pytest tests/test_services.py -v
```

### Full Test Suite
```powershell
pytest tests/ -v
```

### With Coverage
```powershell
pytest tests/ --cov=src --cov-report=html
```

**Expected Output:**
```
tests/test_services.py::TestCommandService::test_create_command PASSED
tests/test_api.py::TestCommandEndpoints::test_execute_command PASSED
======================== 24 passed in 1.23s ========================
```

---

## Step 3: Run API Server (10 seconds startup)

### Terminal 1 - Start API Server
```powershell
python main.py --mode api
```

**Expected Output:**
```
INFO:     Application startup complete
Uvicorn running on http://127.0.0.1:8000
```

### Test API Health
```powershell
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "app": "AI Assistant",
  "version": "1.0.0",
  "mode": "offline",
  "platform": "windows"
}
```

### View API Documentation
```
Open browser: http://localhost:8000/docs
```

---

## Step 4: Run Desktop UI (New Terminal)

### Terminal 2 - Start UI
```powershell
# Make sure you're in the venv
venv\Scripts\activate

# Run UI
python main.py --mode ui
```

**Expected Output:**
```
Main window initialized
Starting desktop UI
```

**What You'll See:**
- Cyberpunk-themed window
- Command input field
- Language and mode selectors
- Tabs for Output, History, Learning
- Voice and Settings buttons

---

## Step 5: Test the System

### In the Desktop UI:

1. **Type a Command**
   - Input: `hello world`
   - Language: English
   - Click "EXECUTE"

2. **Check Output**
   - You should see: "✓ Command executed (ID: 1)"

3. **View History**
   - Click "HISTORY" tab
   - See your commands listed

4. **Check Statistics**
   - Left panel shows: Commands: 1, Executed: 1

5. **Try Voice Input** (if audio configured)
   - Click "🎤 VOICE INPUT"
   - Record: "open file"
   - Click "STOP"
   - Should populate command field

6. **Open Settings**
   - Click "⚙ SETTINGS"
   - Adjust theme, language, TTS
   - Click "OK"

---

## Step 6: Test API Endpoints

### Terminal 3 - Test Endpoints
```powershell
# Execute command
curl -X POST "http://localhost:8000/api/commands/execute?user_id=test&command_text=hello&language=en"

# Get command
curl "http://localhost:8000/api/commands/1"

# Get history
curl "http://localhost:8000/api/commands/user/test"

# Get patterns
curl "http://localhost:8000/api/learning/patterns/test"

# Get stats
curl "http://localhost:8000/api/learning/stats/test"
```

---

## Step 7: Hybrid Mode (Single Terminal)

### Run Both API & UI Together
```powershell
python main.py --mode hybrid
```

**What Happens:**
1. API server starts on port 8000
2. Desktop UI opens automatically
3. Both run in same process
4. Ctrl+C stops both

---

## Step 8: Build Executables

### Windows .exe
```powershell
build_windows.bat
```

**Output:**
```
dist\AIAssistant.exe
```

**Run it:**
```powershell
.\dist\AIAssistant.exe
```

### Linux .deb
```bash
bash build_linux.sh
```

**Output:**
```
ai-assistant_1.0.0_amd64.deb
```

**Install:**
```bash
sudo dpkg -i ai-assistant_1.0.0_amd64.deb
ai-assistant
```

---

## Step 9: Configuration (.env)

### Create Configuration File
```powershell
# Copy template
cp .env.example .env

# Edit with your settings
notepad .env
```

### Key Settings
```env
# Mode
DEFAULT_MODE=offline      # or "online"

# API
API_PORT=8000
API_HOST=127.0.0.1

# Language
LANGUAGE_CODE=en-IN       # or "hi-IN"

# ML
LEARNING_ENABLED=True

# Optional APIs
OPENAI_API_KEY=sk-...
```

---

## Step 10: Monitor Logs

### View Live Logs
```powershell
# Watch log file
Get-Content logs/assistant.log -Tail 20 -Wait

# Or use tail
tail -f logs/assistant.log
```

### Log File Location
```
logs/assistant.log
```

---

## Troubleshooting

### Port Already in Use
```powershell
# Change port
python main.py --mode api --port 8001
```

### Import Errors
```powershell
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Database Errors
```powershell
# Reinitialize
rm databases/assistant.db
python main.py --initialize-db
```

### Test Failures
```powershell
# Check test database
rm tests/test*.db

# Run tests again
pytest tests/
```

### GUI Not Opening
```powershell
# Check PyQt6 is installed
pip install PyQt6 --upgrade

# Try again
python main.py --mode ui
```

---

## Performance Verification

### Check Responsiveness
```powershell
# In UI - Quick test
1. Type "test command"
2. Click EXECUTE
3. Should complete in < 1 second
```

### Test Throughput
```powershell
# Run performance tests
pytest tests/test_e2e.py::TestPerformance -v -s
```

### Monitor Resource Usage
```powershell
# Open Task Manager while running
# AI Assistant should use:
# - RAM: 200-400 MB
# - CPU: < 5% idle, < 30% processing
```

---

## Sample Workflows

### Workflow 1: Command Execution
```
1. Type: "open file" in command field
2. Language: English
3. Mode: Offline
4. Click EXECUTE
5. See result in OUTPUT tab
6. Check HISTORY tab for record
```

### Workflow 2: Learn Patterns
```
1. Execute 3-5 similar commands
   - "open file" (3x)
   - "save file" (2x)
2. Check HISTORY tab
3. Click LEARNING tab
4. See suggested automations
```

### Workflow 3: Create Automation
```
1. Click "🤖 AUTOMATIONS" button
2. Create rule:
   - Trigger: "open browser"
   - Action: "start chrome.exe"
3. Confirm permissions
4. Test trigger with UI
```

### Workflow 4: Voice Input
```
1. Click "🎤 VOICE INPUT" button
2. Record: "play music"
3. Click "STOP"
4. See command auto-filled
5. Click EXECUTE
```

---

## API Testing Tools

### Using cURL
```powershell
# Execute command
curl -X POST "http://localhost:8000/api/commands/execute?user_id=user1&command_text=hello"
```

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/commands/execute",
    params={
        "user_id": "user1",
        "command_text": "hello",
        "language": "en"
    }
)
print(response.json())
```

### Using Postman
1. New request: POST
2. URL: `http://localhost:8000/api/commands/execute`
3. Params:
   - user_id: user1
   - command_text: hello
   - language: en
4. Send

---

## Next Steps

1. ✅ Complete setup
2. ✅ Run tests
3. ✅ Test both API and UI
4. ✅ Configure settings (.env)
5. ✅ Build executables
6. Deploy to production

---

## Support

**Logs**: `logs/assistant.log`  
**Config**: `.env` file  
**Tests**: `pytest tests/`  
**API Docs**: `http://localhost:8000/docs`  
**Guides**: See `docs/` folder  

---

**Everything is ready to run!** Start with:
```powershell
python main.py --mode hybrid
```
