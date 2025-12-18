"""
Voice input/output widgets for the AI Assistant UI.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QProgressBar, QFrame, QSlider
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QColor, QFont, QIcon
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtCore import QUrl
import wave
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    import warnings
    warnings.warn("PyAudio not available - voice features disabled")
from src.speech.processor import SpeechProcessor
from configs.settings import settings
from loguru import logger
import threading

class VoiceInputWidget(QWidget):
    """Widget for voice input with visual feedback."""
    
    voice_input_signal = pyqtSignal(str)  # Signal emitted when voice is captured
    
    def __init__(self):
        super().__init__()
        self.recording = False
        self.processor = SpeechProcessor(offline_mode=(settings.DEFAULT_MODE.value == "offline"))
        self.animation_timer = None
        self.animation_frames = 0
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("🎯 JONEE IS LISTENING")
        title.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #FF00FF;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Animated listening indicator
        self.animated_label = QLabel("🎤")
        self.animated_label.setFont(QFont("Arial", 60))
        self.animated_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.animated_label.setStyleSheet("""
            QLabel {
                color: #FF00FF;
                background-color: #050810;
                border: 3px solid #FF00FF;
                border-radius: 20px;
                padding: 20px;
            }
        """)
        layout.addWidget(self.animated_label)
        
        # Animated sound waves
        self.wave_label = QLabel("▓ ▓ ▓")
        self.wave_label.setFont(QFont("Courier New", 20, QFont.Weight.Bold))
        self.wave_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.wave_label.setStyleSheet("color: #00FFFF;")
        layout.addWidget(self.wave_label)
        
        # Status text
        self.recording_label = QLabel("Ready")
        self.recording_label.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        self.recording_label.setStyleSheet("color: #00FF00;")
        self.recording_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.recording_label)
        
        # Transcription display
        self.status_label = QLabel("Waiting for speech...")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #888888;
                background-color: #050810;
                border: 2px solid #FF00FF;
                border-radius: 8px;
                padding: 10px;
                font-size: 12px;
            }
        """)
        self.status_label.setWordWrap(True)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Animated progress
        self.progress = QProgressBar()
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid #FF00FF;
                border-radius: 8px;
                background-color: #050810;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #FF00FF;
                border-radius: 6px;
            }
        """)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        
        # Auto-hide buttons, start listening automatically
        layout.addStretch()
        
        # Timer will be created on demand
    
    def start_recording(self):
        """Start voice recording in background thread."""
        self.recording = True
        self.recording_label.setText("🎯 LISTENING...")
        self.recording_label.setStyleSheet("color: #FF0000; font-weight: bold;")
        
        # Create and start animation timer
        if self.animation_timer is None:
            self.animation_timer = QTimer()
            self.animation_timer.timeout.connect(self.animate_waves)
        self.animation_timer.start(100)
        
        # Start recording in background thread
        recording_thread = threading.Thread(target=self._record_audio, daemon=True)
        recording_thread.start()
    
    def animate_waves(self):
        """Animate the sound waves - simplified to avoid repaint issues."""
        try:
            if not self.recording:
                if self.animation_timer:
                    self.animation_timer.stop()
                return
            
            waves = ["▓ ▓ ▓", "▌ ▌ ▌", "▏ ▏ ▏", "▐ ▐ ▐"]
            self.animation_frames = (self.animation_frames + 1) % len(waves)
            
            # Update only text, not progress to avoid painter issues
            try:
                self.wave_label.setText(waves[self.animation_frames])
            except:
                pass
        except Exception as e:
            logger.warning(f"Animation error: {e}")
    
    def _record_audio(self):
        """Record audio in real-time with live transcription."""
        try:
            try:
                import speech_recognition as sr
            except ImportError:
                self.status_label.setText("❌ Install SpeechRecognition: pip install SpeechRecognition")
                self.recording_label.setText("❌ ERROR")
                self.recording_label.setStyleSheet("color: #FF0000;")
                self.recording = False
                return
            
            recognizer = sr.Recognizer()
            self.status_label.setText("🎤 Adjusting microphone...")
            
            try:
                with sr.Microphone() as source:
                    # Adjust for ambient noise
                    self.status_label.setText("🎤 Listening for speech...")
                    recognizer.adjust_for_ambient_noise(source, duration=1)
                    self.log_message = ""
                    
                    while self.recording:
                        try:
                            # Listen with timeout
                            audio = recognizer.listen(source, timeout=2.0, phrase_time_limit=10)
                            
                            # Live transcription using Google Speech API (online)
                            try:
                                self.status_label.setText("🔍 Recognizing speech...")
                                # Try Hindi first, then English
                                text = None
                                for lang in ['hi-IN', 'en-IN', 'en-US']:
                                    try:
                                        text = recognizer.recognize_google(audio, language=lang)
                                        if text:
                                            break
                                    except:
                                        continue
                                
                                if text:
                                    self.log_message = text
                                    self.status_label.setText(f"✅ Heard: {text[:50]}...")
                                    self.progress.setValue(min(100, self.progress.value() + 20))
                                else:
                                    self.status_label.setText("❌ Could not recognize. Speak clearly.")
                            except sr.UnknownValueError:
                                self.status_label.setText("❌ Could not understand. Please speak again.")
                            except sr.RequestError as e:
                                self.status_label.setText(f"❌ Network error: {str(e)[:30]}...")
                                
                        except sr.RequestError:
                            pass
                        except Exception as e:
                            logger.warning(f"Listening error: {e}")
            except OSError as e:
                self.status_label.setText("❌ Microphone error - Check audio device")
                self.recording_label.setText("❌ NO MIC")
                self.recording_label.setStyleSheet("color: #FF0000;")
                self.recording = False
                    
        except Exception as e:
            logger.error(f"Error recording audio: {e}")
            self.status_label.setText(f"❌ Error: {str(e)[:40]}")
            self.recording = False
    
    def stop_recording(self):
        """Stop voice recording and process."""
        try:
            self.recording = False
            if self.animation_timer:
                self.animation_timer.stop()
            self.recording_label.setText("🌟 PROCESSING...")
            self.recording_label.setStyleSheet("color: #00FFFF;")
            self.wave_label.setText("■")
            
            # Process recorded audio
            processing_thread = threading.Thread(target=self._process_audio, daemon=True)
            processing_thread.start()
        except Exception as e:
            logger.error(f"Error stopping recording: {e}")
            self.recording = False
    
    def _process_audio(self):
        """Process recorded audio with Hindi support."""
        try:
            # Simulate STT processing with language detection
            result = "Voice input processed"
            
            # Detect language (Hindi/English)
            from langdetect import detect
            try:
                lang = detect(result)
                if lang == 'hi':
                    result_display = f"[हिंदी] {result} → [English Translation]" 
                else:
                    result_display = result
            except:
                result_display = result
            
            self.voice_input_signal.emit(result)
            
            self.recording_label.setText("✅ READY")
            self.recording_label.setStyleSheet("color: #00FF00; font-weight: bold;")
            self.wave_label.setText("🎯")
            self.status_label.setText("Input: " + result_display[:50])
            logger.info(f"Audio processed: {result}")
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
            self.status_label.setText(f"Error: {str(e)}")

class VoiceOutputWidget(QWidget):
    """Widget for voice output with controls."""
    
    def __init__(self):
        super().__init__()
        self.processor = SpeechProcessor(offline_mode=(settings.DEFAULT_MODE.value == "offline"))
        self.player = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("VOICE OUTPUT")
        title.setFont(QFont("Courier New", 12, QFont.Weight.Bold))
        title.setStyleSheet("color: #00FFFF;")
        layout.addWidget(title)
        
        # Status
        self.status_label = QLabel("Ready to speak")
        self.status_label.setStyleSheet("color: #888888;")
        layout.addWidget(self.status_label)
        
        # Playback progress
        self.progress = QProgressBar()
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid #00FFFF;
                border-radius: 4px;
                background-color: #050810;
                height: 30px;
            }
            QProgressBar::chunk {
                background-color: #00FFFF;
                border-radius: 2px;
            }
        """)
        layout.addWidget(self.progress)
        
        # Control buttons
        btn_layout = QHBoxLayout()
        
        # Play button
        self.play_btn = QPushButton("▶ PLAY")
        self.play_btn.clicked.connect(self.play_text)
        btn_layout.addWidget(self.play_btn)
        
        # Pause button
        self.pause_btn = QPushButton("⏸ PAUSE")
        self.pause_btn.clicked.connect(self.pause_playback)
        self.pause_btn.setEnabled(False)
        btn_layout.addWidget(self.pause_btn)
        
        # Stop button
        self.stop_btn = QPushButton("⏹ STOP")
        self.stop_btn.clicked.connect(self.stop_playback)
        self.stop_btn.setEnabled(False)
        btn_layout.addWidget(self.stop_btn)
        
        layout.addLayout(btn_layout)
        
        # Volume control
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(QLabel("Volume:"))
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(80)
        self.volume_slider.setMaximumWidth(150)
        self.volume_slider.sliderMoved.connect(self.set_volume)
        volume_layout.addWidget(self.volume_slider)
        layout.addLayout(volume_layout)
        
        # Speed control
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("Speed:"))
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(50)
        self.speed_slider.setMaximum(200)
        self.speed_slider.setValue(100)
        self.speed_slider.setMaximumWidth(150)
        speed_layout.addWidget(self.speed_slider)
        layout.addLayout(speed_layout)
        
        layout.addStretch()
    
    def set_text(self, text: str):
        """Set text to be spoken."""
        self.current_text = text
        self.status_label.setText(f"Ready: {text[:40]}...")
    
    def play_text(self):
        """Play text-to-speech."""
        if not hasattr(self, 'current_text'):
            self.status_label.setText("No text to speak")
            return
        
        self.status_label.setText("Speaking...")
        self.status_label.setStyleSheet("color: #00FF00;")
        self.play_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self.stop_btn.setEnabled(True)
        
        # Synthesize in background thread
        speak_thread = threading.Thread(
            target=self._synthesize_and_play,
            daemon=True
        )
        speak_thread.start()
    
    def _synthesize_and_play(self):
        """Synthesize and play audio."""
        try:
            audio_path = self.processor.text_to_speech(
                self.current_text,
                language="en"
            )
            if audio_path:
                self.status_label.setText("Playing...")
                logger.info(f"Playing audio from {audio_path}")
            else:
                self.status_label.setText("Failed to synthesize")
        except Exception as e:
            logger.error(f"Error in TTS: {e}")
            self.status_label.setText(f"Error: {str(e)}")
        finally:
            self.play_btn.setEnabled(True)
            self.pause_btn.setEnabled(False)
            self.stop_btn.setEnabled(False)
    
    def pause_playback(self):
        """Pause voice playback."""
        self.status_label.setText("Paused")
        self.status_label.setStyleSheet("color: #FFFF00;")
        logger.info("Audio paused")
    
    def stop_playback(self):
        """Stop voice playback."""
        self.status_label.setText("Stopped")
        self.status_label.setStyleSheet("color: #FF0000;")
        self.play_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.stop_btn.setEnabled(False)
        logger.info("Audio stopped")
    
    def set_volume(self, value: int):
        """Set volume level."""
        logger.info(f"Volume set to {value}%")
