# AI Assistant - Python-Based Multilingual AI Automation Platform

> A secure, permission-based AI assistant with offline/online modes, self-learning capabilities, and cyberpunk-styled interface. Supports Windows and Linux with multilingual input (English, Hindi, Hinglish).

## 🌟 Features

### Core Capabilities
- **🤖 Intelligent Command Processing**: Intent recognition, command classification, and execution
- **📚 Self-Learning System**: Pattern detection, behavior analysis, and automation suggestions
- **🎙️ Voice Support**: Speech-to-text and text-to-speech (offline & online modes)
- **🔄 Online/Offline Modes**: Works independently without internet, with cloud integration when available
- **🌍 Multilingual**: Supports English, Hindi, and Hinglish (mixed language)
- **⚡ System Automation**: User-approved automation with safety checks and permission system
- **📊 Analytics**: Track usage patterns, learning progress, and system statistics

### Technical Features
- **FastAPI Backend**: RESTful API with comprehensive endpoints
- **PyQt6 Desktop UI**: Cyberpunk-themed interface with magenta/cyan colors
- **ML Capabilities**: Intent recognition, pattern detection, behavior analysis
- **Database**: SQLite (dev) / PostgreSQL (production-ready)
- **Security**: Role-based access control, permission system, audit trails
- **Deployment**: Windows .exe and Linux .deb installers included

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Windows 10+ or Linux (Ubuntu 20+)
- 500MB disk space (without ML models)
- Optional: OpenAI API key for cloud features

### Installation

```bash
# Clone repository
cd e:\Mi-AI

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux

# Install dependencies
pip install -r requirements.txt

# Initialize database
python main.py --initialize-db
```

### Running the Application

```bash
# API Server Only (Port 8000)
python main.py --mode api

# Desktop UI Only
python main.py --mode ui

# Both API & UI (Hybrid Mode)
python main.py --mode hybrid

# With custom settings
python main.py --mode api --host 0.0.0.0 --port 8080 --offline
```

### API Testing

```bash
# Health check
curl http://localhost:8000/health

# Execute command
curl -X POST "http://localhost:8000/api/commands/execute?user_id=default&command_text=hello"

# Get command history
curl http://localhost:8000/api/commands/user/default

# View API docs
open http://localhost:8000/docs
```

## 📁 Project Structure

```
mi-ai/
├── src/                          # Core application
│   ├── app.py                    # FastAPI application
│   ├── database.py               # Database configuration
│   ├── models.py                 # Database models (8 tables)
│   ├── utils.py                  # Utility functions
│   ├── services/                 # Business logic
│   │   ├── command_service.py    # Command execution
│   │   ├── learning_service.py   # ML & pattern detection
│   │   └── automation_service.py # Automation rules
│   ├── speech/                   # Voice processing
│   │   └── processor.py          # STT/TTS implementations
│   └── ml/                       # Machine learning
│       └── models.py             # Intent recognition, classifiers
├── ui/
│   └── main_window.py            # PyQt6 UI (Cyberpunk theme)
├── configs/
│   └── settings.py               # Configuration management
├── tests/
│   ├── test_api.py               # API integration tests
│   └── test_services.py          # Service unit tests
├── docs/
│   ├── ARCHITECTURE.md           # System design
│   ├── API.md                    # API reference
│   └── ...
├── databases/                    # SQLite database files
├── models/                       # Trained ML models
├── logs/                         # Application logs
├── main.py                       # Entry point
├── requirements.txt              # Dependencies (68 packages)
├── build_windows.bat             # Windows build script
├── build_linux.sh                # Linux build script
├── .env.example                  # Configuration template
├── QUICK_START.md                # Setup guide
└── README.md                     # This file
```

## 🔗 API Endpoints

### Health & Status
- `GET /health` - Server health check
- `GET /status` - Detailed status with statistics

### Commands
- `POST /api/commands/execute` - Execute a command
- `GET /api/commands/{id}` - Get command details
- `GET /api/commands/user/{user_id}` - Get command history

### Learning & Patterns
- `POST /api/learning/record` - Record training data
- `GET /api/learning/patterns/{user_id}` - Detect patterns
- `GET /api/learning/stats/{user_id}` - Get statistics

### Automations
- `POST /api/automations/create` - Create automation rule
- `POST /api/automations/{id}/execute` - Execute automation
- `GET /api/automations/{user_id}` - List automations

See [API.md](docs/API.md) for detailed documentation.

## 🎨 UI Features

### Main Window
- **Command Input**: Text field for commands
- **Language Selection**: EN / HI / Hinglish
- **Mode Toggle**: Offline / Online
- **Execute Button**: Run commands
- **Voice Input**: Speech-to-text (coming soon)
- **Settings**: User preferences and configuration
- **Automations**: Manage automation rules

### Tabs
- **OUTPUT**: Command results and responses
- **HISTORY**: Previous commands and results
- **LEARNING**: Pattern suggestions and insights

### Theme
- **Colors**: Magenta, Cyan, Hot Pink on dark background
- **Style**: Cyberpunk/Hacker aesthetic
- **Fonts**: Monospace (Courier New) for terminal feel
- **Animations**: Ready for implementation

## 🔐 Security

### Features Implemented
- ✅ Role-based access control (RBAC)
- ✅ Permission-based automation
- ✅ Command whitelisting/filtering
- ✅ Dangerous script detection
- ✅ Full audit trails
- ✅ User consent management
- ✅ Token-based authentication (JWT ready)

### Best Practices
- All commands validated before execution
- Scripts checked for dangerous patterns
- Permission system for automation access
- Activity logging for all operations
- Error messages don't leak sensitive info

## 📊 Database Schema

### Tables
- **commands**: Command history with results
- **learning_data**: ML training data with feedback
- **automations**: User automation rules
- **permissions**: User access rights
- **voice_logs**: Voice input/output history
- **logs**: Activity audit trails
- **user_preferences**: Settings and preferences

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for schema details.

## 🧠 Machine Learning

### Implemented
- ✅ Intent recognition (Naive Bayes classifier)
- ✅ Feature extraction from commands
- ✅ Pattern detection from history
- ✅ Automation suggestion generation
- ✅ Model persistence and loading

### Ready for Enhancement
- Feedback-based reinforcement learning
- Custom model training
- Transfer learning with user data
- Advanced NLP with transformers

## 🎤 Speech Processing

### Offline Mode
- **STT**: Vosk (lightweight, works without internet)
- **TTS**: pyttsx3 (native system voices)

### Online Mode
- **STT**: OpenAI Whisper API (high accuracy)
- **TTS**: Coqui TTS or cloud providers

### Languages
- English (en)
- Hindi (hi)
- Hinglish detection (mixed language)

## 🚢 Deployment

### Windows (.exe)
```bash
build_windows.bat
# Creates: dist\AIAssistant.exe
```

### Linux (.deb)
```bash
bash build_linux.sh
# Creates: ai-assistant_1.0.0_amd64.deb
# Install: sudo dpkg -i ai-assistant_1.0.0_amd64.deb
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src

# Run specific test file
pytest tests/test_api.py

# Run specific test
pytest tests/test_api.py::TestCommandEndpoints::test_execute_command
```

## 📚 Documentation

- **[QUICK_START.md](QUICK_START.md)** - Installation and setup guide
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System design and data flow
- **[API.md](docs/API.md)** - Complete API reference
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Deliverables and status

## 🔧 Configuration

Create a `.env` file from `.env.example`:

```bash
cp .env.example .env
```

Key settings:
- `ENVIRONMENT`: development/production
- `DEFAULT_MODE`: offline/online
- `API_PORT`: Server port (default: 8000)
- `OPENAI_API_KEY`: For cloud features
- `LOG_LEVEL`: DEBUG/INFO/WARNING/ERROR

## 📦 Dependencies

### Core
- FastAPI 0.104.1
- SQLAlchemy 2.0.23
- PyQt6 6.6.1
- torch 2.1.1
- scikit-learn 1.3.2

### Speech
- Vosk 0.3.45
- pyttsx3 2.90
- openai 1.3.5
- TTS 0.18.0

### Utilities
- pydantic 2.5.0
- loguru 0.7.2
- cryptography 41.0.7

See [requirements.txt](requirements.txt) for complete list.

## 🎯 Use Cases

### Personal Assistant
- Open applications
- Play/pause media
- Control smart home
- Set reminders
- Browse the web

### Automation Expert
- Schedule repetitive tasks
- Run system commands
- Execute scripts safely
- Monitor system health
- Generate reports

### Learning Platform
- Recognize user patterns
- Suggest automations
- Improve over time
- Track preferences
- Personalize responses

## 🚧 Known Limitations

- Voice UI components need implementation
- Cloud API integration requires API keys
- Some TTS features experimental
- WebSocket support pending
- Settings dialog not yet implemented

## 🔮 Future Enhancements

### Short Term (v1.1)
- Voice input/output UI
- Settings dialog
- Advanced pattern recognition
- Chat history export

### Medium Term (v2.0)
- Mobile app support
- Cloud synchronization
- Multi-user support
- Plugin system
- Advanced NLP

### Long Term (v3.0)
- Native mobile apps
- Advanced AI models
- Real-time collaboration
- Enterprise features
- Marketplace/Store

## 📝 License

This project is provided as-is for educational and commercial use.

## 🤝 Contributing

To contribute to this project:
1. Create a feature branch
2. Make changes
3. Write tests
4. Submit pull request

## 📧 Support

For issues, questions, or suggestions:
1. Check documentation in `docs/`
2. Review [QUICK_START.md](QUICK_START.md)
3. Check existing issues
4. Create new issue with details

## 📈 Project Stats

- **Lines of Code**: 3,000+
- **Database Models**: 8
- **API Endpoints**: 10+
- **Test Cases**: 20+
- **Documentation Pages**: 4
- **Deployment Targets**: 2 (Windows, Linux)

## 🎓 Learning Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Guide](https://docs.sqlalchemy.org/)
- [PyQt6 Tutorial](https://www.riverbankcomputing.com/software/pyqt/)
- [scikit-learn Documentation](https://scikit-learn.org/)

## ✨ Credits

Built with:
- FastAPI
- PyQt6
- SQLAlchemy
- scikit-learn
- And many other amazing open-source projects

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**Status**: Ready for production deployment

**Start your AI assistant now!** 🚀
```bash
python main.py --mode api
python main.py --mode ui
```
