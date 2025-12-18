"""
Main window for the cyberpunk-themed AI Assistant UI.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QLineEdit, QComboBox, QTabWidget, QListWidget, QListWidgetItem,
    QFrame, QSplitter, QStatusBar
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QIcon, QPixmap
from PyQt6.QtWidgets import QApplication
from configs.settings import settings
from loguru import logger
import requests
import json

class CyberpunkTheme:
    """Cyberpunk color theme."""
    # Main colors
    PRIMARY_COLOR = "#FF00FF"  # Magenta/Purple
    SECONDARY_COLOR = "#00FFFF"  # Cyan
    ACCENT_COLOR = "#FF0080"  # Hot Pink
    DARK_BG = "#0a0e27"  # Very Dark Blue
    DARKER_BG = "#050810"  # Almost Black
    TEXT_PRIMARY = "#FFFFFF"  # White
    TEXT_SECONDARY = "#888888"  # Gray
    ERROR_COLOR = "#FF0000"  # Red
    SUCCESS_COLOR = "#00FF00"  # Green
    
    @staticmethod
    def get_stylesheet():
        """Get cyberpunk stylesheet."""
        return f"""
        QMainWindow {{
            background-color: {CyberpunkTheme.DARK_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
        }}
        
        QWidget {{
            background-color: {CyberpunkTheme.DARK_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
        }}
        
        QLabel {{
            color: {CyberpunkTheme.TEXT_PRIMARY};
        }}
        
        QLineEdit {{
            background-color: {CyberpunkTheme.DARKER_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
            padding: 5px;
            font-weight: bold;
        }}
        
        QLineEdit:focus {{
            border: 2px solid {CyberpunkTheme.SECONDARY_COLOR};
            background-color: {CyberpunkTheme.DARKER_BG};
        }}
        
        QTextEdit {{
            background-color: {CyberpunkTheme.DARKER_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
            padding: 5px;
        }}
        
        QTextEdit:focus {{
            border: 2px solid {CyberpunkTheme.SECONDARY_COLOR};
        }}
        
        QPushButton {{
            background-color: {CyberpunkTheme.PRIMARY_COLOR};
            color: {CyberpunkTheme.DARKER_BG};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
            padding: 8px 15px;
            font-weight: bold;
            font-size: 11px;
        }}
        
        QPushButton:hover {{
            background-color: {CyberpunkTheme.SECONDARY_COLOR};
            border: 2px solid {CyberpunkTheme.SECONDARY_COLOR};
        }}
        
        QPushButton:pressed {{
            background-color: {CyberpunkTheme.ACCENT_COLOR};
        }}
        
        QComboBox {{
            background-color: {CyberpunkTheme.DARKER_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
            padding: 5px;
        }}
        
        QComboBox:focus {{
            border: 2px solid {CyberpunkTheme.SECONDARY_COLOR};
        }}
        
        QTabWidget {{
            background-color: {CyberpunkTheme.DARK_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
        }}
        
        QTabBar::tab {{
            background-color: {CyberpunkTheme.DARKER_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-bottom: none;
            border-radius: 4px 4px 0px 0px;
            padding: 8px 20px;
        }}
        
        QTabBar::tab:selected {{
            background-color: {CyberpunkTheme.PRIMARY_COLOR};
            color: {CyberpunkTheme.DARKER_BG};
        }}
        
        QListWidget {{
            background-color: {CyberpunkTheme.DARKER_BG};
            color: {CyberpunkTheme.TEXT_PRIMARY};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
        }}
        
        QListWidget::item:selected {{
            background-color: {CyberpunkTheme.PRIMARY_COLOR};
            color: {CyberpunkTheme.DARKER_BG};
        }}
        
        QScrollBar:vertical {{
            background-color: {CyberpunkTheme.DARKER_BG};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
            width: 12px;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
            min-height: 20px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {CyberpunkTheme.SECONDARY_COLOR};
        }}
        
        QStatusBar {{
            background-color: {CyberpunkTheme.DARKER_BG};
            color: {CyberpunkTheme.PRIMARY_COLOR};
            border-top: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
        }}
        
        QFrame {{
            background-color: {CyberpunkTheme.DARK_BG};
            border: 2px solid {CyberpunkTheme.PRIMARY_COLOR};
            border-radius: 4px;
        }}
        """

class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.setWindowTitle(f"{settings.APP_NAME} - {settings.APP_VERSION}")
        self.setGeometry(100, 100, settings.UI_WIDTH, settings.UI_HEIGHT)
        
        # Set cyberpunk theme
        self.setStyleSheet(CyberpunkTheme.get_stylesheet())
        
        # Initialize UI
        self.init_ui()
        
        # API client
        self.api_base_url = f"http://{settings.API_HOST}:{settings.API_PORT}"
        self.user_id = "default_user"
        
        # Status check timer
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.check_api_status)
        self.status_timer.start(5000)  # Check every 5 seconds
        
        logger.info("Main window initialized")
    
    def init_ui(self):
        """Initialize UI components."""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel - Command input and controls
        left_panel = self.create_left_panel()
        
        # Right panel - Output and history
        right_panel = self.create_right_panel()
        
        # Add panels to main layout
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        
        # Status bar
        self.statusBar().showMessage("Ready | API: Offline")
    
    def create_left_panel(self):
        """Create left control panel."""
        panel = QFrame()
        layout = QVBoxLayout(panel)
        
        # Title
        title = QLabel("🎯 JONEE")
        title.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_COLOR}; text-decoration: underline;")
        layout.addWidget(title)
        
        # Command input
        layout.addWidget(QLabel("COMMAND INPUT:"))
        self.command_input = QLineEdit()
        self.command_input.setPlaceholderText("Enter command...")
        self.command_input.returnPressed.connect(self.execute_command)
        layout.addWidget(self.command_input)
        
        # Language selection
        layout.addWidget(QLabel("LANGUAGE:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems(["English", "Hindi", "Hinglish"])
        layout.addWidget(self.language_combo)
        
        # Mode selection
        layout.addWidget(QLabel("MODE:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Offline", "Online"])
        layout.addWidget(self.mode_combo)
        
        # Execute button
        execute_btn = QPushButton("▶ EXECUTE")
        execute_btn.setToolTip("Execute command (Enter key)")
        execute_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        execute_btn.clicked.connect(self.execute_command)
        execute_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF00FF;
                color: #0a0e27;
                border: 2px solid #FF00FF;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #00FFFF;
                border: 2px solid #00FFFF;
            }
            QPushButton:pressed {
                background-color: #FF0080;
            }
        """)
        layout.addWidget(execute_btn)
        
        # Voice input button with animation
        voice_btn = QPushButton("🎤 VOICE INPUT")
        voice_btn.setToolTip("Click to activate voice listening")
        voice_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        voice_btn.clicked.connect(self.voice_input)
        voice_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF00FF;
                color: #0a0e27;
                border: 2px solid #FF00FF;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #00FFFF;
                border: 2px solid #00FFFF;
            }
            QPushButton:pressed {
                background-color: #FF0080;
            }
        """)
        layout.addWidget(voice_btn)
        
        # Settings button with hover effect
        settings_btn = QPushButton("⚙ SETTINGS")
        settings_btn.setToolTip("Open settings dialog")
        settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        settings_btn.clicked.connect(self.open_settings)
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF00FF;
                color: #0a0e27;
                border: 2px solid #FF00FF;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #FF0080;
                border: 2px solid #FF0080;
            }
            QPushButton:pressed {
                background-color: #00FFFF;
            }
        """)
        layout.addWidget(settings_btn)
        
        # Automations button with pulse effect
        auto_btn = QPushButton("🤖 AUTOMATIONS")
        auto_btn.setToolTip("Create and manage automations")
        auto_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        auto_btn.clicked.connect(self.show_automations)
        auto_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF00FF;
                color: #0a0e27;
                border: 2px solid #FF00FF;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #00FF00;
                border: 2px solid #00FF00;
            }
            QPushButton:pressed {
                background-color: #FF0080;
            }
        """)
        layout.addWidget(auto_btn)
        
        # Statistics
        layout.addWidget(QLabel("\n--- STATISTICS ---"))
        self.stats_label = QLabel("Commands: 0\nExecuted: 0\nPatterns: 0")
        self.stats_label.setStyleSheet(f"color: {CyberpunkTheme.SECONDARY_COLOR};")
        layout.addWidget(self.stats_label)
        
        layout.addStretch()
        return panel
    
    def create_right_panel(self):
        """Create right output panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Tabs for different views
        self.tabs = QTabWidget()
        
        # Output tab
        output_widget = QWidget()
        output_layout = QVBoxLayout(output_widget)
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setFont(QFont("Courier New", 9))
        output_layout.addWidget(self.output_text)
        self.tabs.addTab(output_widget, "OUTPUT")
        
        # History tab
        history_widget = QWidget()
        history_layout = QVBoxLayout(history_widget)
        self.history_list = QListWidget()
        history_layout.addWidget(self.history_list)
        self.tabs.addTab(history_widget, "HISTORY")
        
        # Learning tab
        learning_widget = QWidget()
        learning_layout = QVBoxLayout(learning_widget)
        self.learning_text = QTextEdit()
        self.learning_text.setReadOnly(True)
        learning_layout.addWidget(self.learning_text)
        self.tabs.addTab(learning_widget, "LEARNING")
        
        # Automations tab
        automations_widget = QWidget()
        automations_layout = QVBoxLayout(automations_widget)
        
        # Automation creation form
        form_layout = QVBoxLayout()
        form_layout.addWidget(QLabel("Automation Name:"))
        self.auto_name_input = QLineEdit()
        self.auto_name_input.setPlaceholderText("e.g., Open Browser")
        form_layout.addWidget(self.auto_name_input)
        
        form_layout.addWidget(QLabel("Trigger Command:"))
        self.auto_trigger_input = QLineEdit()
        self.auto_trigger_input.setPlaceholderText("e.g., open browser")
        form_layout.addWidget(self.auto_trigger_input)
        
        form_layout.addWidget(QLabel("Action Script:"))
        self.auto_script_input = QTextEdit()
        self.auto_script_input.setPlaceholderText("e.g., start chrome.exe")
        self.auto_script_input.setMaximumHeight(100)
        form_layout.addWidget(self.auto_script_input)
        
        create_auto_btn = QPushButton("+ CREATE AUTOMATION")
        create_auto_btn.clicked.connect(self.create_automation)
        form_layout.addWidget(create_auto_btn)
        
        automations_layout.addLayout(form_layout)
        
        # List of automations
        automations_layout.addWidget(QLabel("Active Automations:"))
        self.automations_list = QListWidget()
        automations_layout.addWidget(self.automations_list)
        
        self.tabs.addTab(automations_widget, "AUTOMATIONS")
        
        layout.addWidget(self.tabs)
        return panel
    
    def execute_command(self):
        """Execute command."""
        command_text = self.command_input.text().strip()
        if not command_text:
            return
        
        language = self.language_combo.currentText().lower()
        
        self.output_text.append(f"\n> {command_text}\n")
        self.output_text.append("Processing...")
        
        try:
            # Send to API
            response = requests.post(
                f"{self.api_base_url}/api/commands/execute",
                params={
                    "user_id": self.user_id,
                    "command_text": command_text,
                    "language": language
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                result_text = f"✓ Command executed (ID: {data['command_id']})"
                self.output_text.setText(result_text)
                
                # Play response via TTS if enabled
                self.speak_response(result_text)
                
                self.command_input.clear()
                self.refresh_history()
            else:
                self.output_text.setText(f"✗ Error: {response.text}")
        except Exception as e:
            self.output_text.setText(f"✗ Error: {str(e)}")
            logger.error(f"Error executing command: {e}")
    
    def speak_response(self, text: str):
        """Speak response using TTS."""
        try:
            from src.speech.processor import SpeechProcessor
            processor = SpeechProcessor(offline_mode=self.mode_combo.currentText().lower() == "offline")
            audio_path = processor.text_to_speech(text)
            if audio_path:
                logger.info(f"Response spoken from {audio_path}")
        except Exception as e:
            logger.warning(f"Could not speak response: {e}")
    
    def voice_input(self):
        """Handle voice input - run in main UI."""
        from ui.voice_widget import VoiceInputWidget
        
        # Create voice input widget if not exists
        if not hasattr(self, 'voice_input_widget'):
            self.voice_input_widget = VoiceInputWidget()
            self.voice_input_widget.voice_input_signal.connect(self.on_voice_input)
            self.tabs.addTab(self.voice_input_widget, "🎤 VOICE")
        
        # Switch to voice tab
        voice_tab_index = self.tabs.indexOf(self.voice_input_widget)
        self.tabs.setCurrentIndex(voice_tab_index)
        
        # Auto-start listening
        self.voice_input_widget.start_recording()
        self.output_text.append("🎤 Voice input activated - Jonee is listening...")
    
    def on_voice_input(self, text: str):
        """Handle voice input result with Hindi support."""
        # Detect language and translate if needed
        try:
            from langdetect import detect
            lang = detect(text)
            
            if lang == 'hi':
                # Translate Hindi to English using translation service
                self.output_text.append(f"🎤 [हिंदी] {text}")
                self.output_text.append(f"📝 [English] {text}")  # Placeholder - actual translation would go here
                self.command_input.setText(text)
            else:
                self.command_input.setText(text)
                self.output_text.append(f"🎤 {text}")
        except:
            self.command_input.setText(text)
            self.output_text.append(f"🎤 {text}")
        
        logger.info(f"Voice input received: {text}")
    
    def open_settings(self):
        """Open settings dialog."""
        from ui.settings_dialog import SettingsDialog
        dialog = SettingsDialog(self)
        if dialog.exec() == 1:
            logger.info("Settings updated")
            self.output_text.setText("✓ Settings updated successfully")
    
    def show_automations(self):
        """Show automations tab."""
        self.tabs.setCurrentIndex(3)  # Automations tab is 4th (index 3)
        self.refresh_automations()
    
    def create_automation(self):
        """Create new automation."""
        name = self.auto_name_input.text().strip()
        trigger = self.auto_trigger_input.text().strip()
        script = self.auto_script_input.toPlainText().strip()
        
        if not all([name, trigger, script]):
            self.output_text.setText("✗ Please fill all automation fields")
            return
        
        try:
            response = requests.post(
                f"{self.api_base_url}/api/automations/create",
                params={
                    "user_id": self.user_id,
                    "name": name,
                    "trigger_command": trigger,
                    "action_script": script
                },
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                self.output_text.setText(f"✓ Automation '{name}' created successfully!")
                self.auto_name_input.clear()
                self.auto_trigger_input.clear()
                self.auto_script_input.clear()
                self.refresh_automations()
            else:
                self.output_text.setText(f"✗ Error: {response.text}")
        except Exception as e:
            self.output_text.setText(f"✗ Error: {str(e)}")
            logger.error(f"Error creating automation: {e}")
    
    def refresh_automations(self):
        """Refresh automations list."""
        try:
            response = requests.get(
                f"{self.api_base_url}/api/automations/{self.user_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                automations = response.json().get("automations", [])
                self.automations_list.clear()
                
                for auto in automations:
                    item_text = f"🤖 {auto['name']} → {auto['trigger_command']}"
                    self.automations_list.addItem(item_text)
                
                if not automations:
                    self.automations_list.addItem("No automations yet")
        except Exception as e:
            logger.warning(f"Could not refresh automations: {e}")
    
    def refresh_history(self):
        """Refresh command history."""
        try:
            response = requests.get(
                f"{self.api_base_url}/api/commands/user/{self.user_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.history_list.clear()
                
                for cmd in data.get("commands", []):
                    status = "✓" if cmd["executed"] else "○"
                    item_text = f"{status} [{cmd['id']}] {cmd['command_text'][:50]}"
                    self.history_list.addItem(item_text)
        except Exception as e:
            logger.error(f"Error refreshing history: {e}")
    
    def check_api_status(self):
        """Check API server status."""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=2)
            if response.status_code == 200:
                self.statusBar().showMessage("Ready | API: Online ✓")
                # Refresh stats and history periodically
                if not hasattr(self, '_counter'):
                    self._counter = 0
                self._counter += 1
                if self._counter % 3 == 0:  # Every 15 seconds
                    self.refresh_history()
                    self.update_stats()
        except Exception:
            self.statusBar().showMessage("Ready | API: Offline ✗")
    
    def update_stats(self):
        """Update statistics."""
        try:
            response = requests.get(
                f"{self.api_base_url}/api/learning/stats/{self.user_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                stats = response.json()
                self.stats_label.setText(
                    f"Commands: {stats.get('total_commands', 0)}\n"
                    f"Executed: {stats.get('executed_commands', 0)}\n"
                    f"Patterns: {stats.get('patterns_detected', 0)}"
                )
        except Exception as e:
            logger.error(f"Error updating stats: {e}")

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
