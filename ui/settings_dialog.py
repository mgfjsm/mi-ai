"""
Settings and preferences dialog.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QCheckBox, QSlider, QPushButton, QTabWidget,
    QWidget, QGroupBox, QSpinBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from configs.settings import settings
from loguru import logger

class SettingsDialog(QDialog):
    """Settings and preferences dialog."""
    
    settings_changed = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setGeometry(100, 100, 600, 500)
        self.current_settings = {}
        self.init_ui()
    
    def init_ui(self):
        """Initialize settings UI."""
        layout = QVBoxLayout(self)
        
        # Tabs
        tabs = QTabWidget()
        tabs.addTab(self.create_general_tab(), "General")
        tabs.addTab(self.create_speech_tab(), "Speech")
        tabs.addTab(self.create_ml_tab(), "Learning")
        tabs.addTab(self.create_security_tab(), "Security")
        
        layout.addWidget(tabs)
        
        # Button layout
        btn_layout = QHBoxLayout()
        
        apply_btn = QPushButton("Apply")
        apply_btn.clicked.connect(self.apply_settings)
        btn_layout.addWidget(apply_btn)
        
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def create_general_tab(self):
        """Create general settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Theme
        theme_layout = QHBoxLayout()
        theme_layout.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["cyberpunk", "dark", "light"])
        self.theme_combo.setCurrentText(settings.UI_THEME)
        theme_layout.addWidget(self.theme_combo)
        theme_layout.addStretch()
        layout.addLayout(theme_layout)
        
        # Environment
        env_layout = QHBoxLayout()
        env_layout.addWidget(QLabel("Environment:"))
        self.env_combo = QComboBox()
        self.env_combo.addItems(["development", "production"])
        self.env_combo.setCurrentText(settings.ENVIRONMENT.value)
        env_layout.addWidget(self.env_combo)
        env_layout.addStretch()
        layout.addLayout(env_layout)
        
        # Debug mode
        self.debug_check = QCheckBox("Debug Mode")
        self.debug_check.setChecked(settings.DEBUG)
        layout.addWidget(self.debug_check)
        
        # Log level
        log_layout = QHBoxLayout()
        log_layout.addWidget(QLabel("Log Level:"))
        self.log_combo = QComboBox()
        self.log_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.log_combo.setCurrentText(settings.LOG_LEVEL)
        log_layout.addWidget(self.log_combo)
        log_layout.addStretch()
        layout.addLayout(log_layout)
        
        layout.addStretch()
        return widget
    
    def create_speech_tab(self):
        """Create speech settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Language
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("Language:"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["en", "hi", "hi-en"])
        self.lang_combo.setCurrentText(settings.LANGUAGE_CODE.split("-")[0])
        lang_layout.addWidget(self.lang_combo)
        lang_layout.addStretch()
        layout.addLayout(lang_layout)
        
        # TTS Engine
        tts_layout = QHBoxLayout()
        tts_layout.addWidget(QLabel("TTS Engine:"))
        self.tts_combo = QComboBox()
        self.tts_combo.addItems(["pyttsx3", "coqui", "cloud"])
        tts_layout.addWidget(self.tts_combo)
        tts_layout.addStretch()
        layout.addLayout(tts_layout)
        
        # Voice speed
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("Speech Speed:"))
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(50)
        self.speed_slider.setMaximum(200)
        self.speed_slider.setValue(100)
        self.speed_slider.setMaximumWidth(200)
        speed_layout.addWidget(self.speed_slider)
        self.speed_label = QLabel("100%")
        speed_layout.addWidget(self.speed_label)
        self.speed_slider.valueChanged.connect(
            lambda v: self.speed_label.setText(f"{v}%")
        )
        layout.addLayout(speed_layout)
        
        # Volume
        vol_layout = QHBoxLayout()
        vol_layout.addWidget(QLabel("Volume:"))
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(80)
        self.volume_slider.setMaximumWidth(200)
        vol_layout.addWidget(self.volume_slider)
        self.vol_label = QLabel("80%")
        vol_layout.addWidget(self.vol_label)
        self.volume_slider.valueChanged.connect(
            lambda v: self.vol_label.setText(f"{v}%")
        )
        layout.addLayout(vol_layout)
        
        # Enable voice
        self.voice_check = QCheckBox("Enable Voice Input/Output")
        self.voice_check.setChecked(True)
        layout.addWidget(self.voice_check)
        
        layout.addStretch()
        return widget
    
    def create_ml_tab(self):
        """Create ML settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Learning enabled
        self.learning_check = QCheckBox("Enable Learning")
        self.learning_check.setChecked(settings.LEARNING_ENABLED)
        layout.addWidget(self.learning_check)
        
        # Auto-suggest automations
        self.automate_check = QCheckBox("Auto-Suggest Automations")
        self.automate_check.setChecked(True)
        layout.addWidget(self.automate_check)
        
        # Min pattern count
        pattern_layout = QHBoxLayout()
        pattern_layout.addWidget(QLabel("Min Pattern Count:"))
        self.pattern_spin = QSpinBox()
        self.pattern_spin.setMinimum(1)
        self.pattern_spin.setMaximum(20)
        self.pattern_spin.setValue(3)
        pattern_layout.addWidget(self.pattern_spin)
        pattern_layout.addStretch()
        layout.addLayout(pattern_layout)
        
        # Confidence threshold
        conf_layout = QHBoxLayout()
        conf_layout.addWidget(QLabel("Confidence Threshold:"))
        self.confidence_spin = QDoubleSpinBox()
        self.confidence_spin.setMinimum(0.0)
        self.confidence_spin.setMaximum(1.0)
        self.confidence_spin.setSingleStep(0.1)
        self.confidence_spin.setValue(0.5)
        conf_layout.addWidget(self.confidence_spin)
        conf_layout.addStretch()
        layout.addLayout(conf_layout)
        
        layout.addStretch()
        return widget
    
    def create_security_tab(self):
        """Create security settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Auto-confirm automations
        self.confirm_check = QCheckBox("Require Confirmation for Automations")
        self.confirm_check.setChecked(True)
        layout.addWidget(self.confirm_check)
        
        # Log activities
        self.log_check = QCheckBox("Log All Activities")
        self.log_check.setChecked(True)
        layout.addWidget(self.log_check)
        
        # Encryption
        self.encrypt_check = QCheckBox("Encrypt Sensitive Data")
        self.encrypt_check.setChecked(True)
        layout.addWidget(self.encrypt_check)
        
        # API Key management
        key_group = QGroupBox("API Keys")
        key_layout = QVBoxLayout(key_group)
        
        key_layout.addWidget(QLabel("OpenAI API Key:"))
        self.openai_key = QLineEdit()
        self.openai_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.openai_key.setPlaceholderText("sk-...")
        key_layout.addWidget(self.openai_key)
        
        layout.addWidget(key_group)
        layout.addStretch()
        return widget
    
    def apply_settings(self):
        """Apply settings."""
        self.current_settings = {
            "theme": self.theme_combo.currentText(),
            "environment": self.env_combo.currentText(),
            "debug": self.debug_check.isChecked(),
            "log_level": self.log_combo.currentText(),
            "language": self.lang_combo.currentText(),
            "tts_engine": self.tts_combo.currentText(),
            "voice_speed": self.speed_slider.value(),
            "volume": self.volume_slider.value(),
            "learning_enabled": self.learning_check.isChecked(),
        }
        self.settings_changed.emit(self.current_settings)
        logger.info(f"Settings applied: {self.current_settings}")
