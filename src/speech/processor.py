"""
Speech processing module for STT and TTS.
Supports both offline and online modes.
"""

from typing import Optional, Tuple
from abc import ABC, abstractmethod
from loguru import logger
from configs.settings import settings
import pyttsx3
from langdetect import detect_langs
import os

class SpeechToText(ABC):
    """Abstract base class for STT."""
    
    @abstractmethod
    def transcribe(self, audio_path: str) -> Tuple[str, str, float]:
        """Transcribe audio file.
        
        Returns:
            Tuple of (text, language, confidence)
        """
        pass

class TextToSpeech(ABC):
    """Abstract base class for TTS."""
    
    @abstractmethod
    def synthesize(self, text: str, language: str = "en") -> str:
        """Synthesize text to speech.
        
        Args:
            text: Text to synthesize
            language: Language code (en, hi, etc.)
        
        Returns:
            Path to generated audio file
        """
        pass

class VoskSTT(SpeechToText):
    """Offline STT using Vosk."""
    
    def __init__(self):
        """Initialize Vosk STT."""
        try:
            import vosk
            self.vosk = vosk
            logger.info("Vosk STT initialized")
        except ImportError:
            logger.error("Vosk not installed. Install with: pip install vosk")
            raise
    
    def transcribe(self, audio_path: str) -> Tuple[str, str, float]:
        """Transcribe audio using Vosk."""
        try:
            # Placeholder implementation
            # In production, integrate with actual Vosk API
            logger.info(f"Transcribing {audio_path} with Vosk")
            return ("Transcribed text", "en", 0.85)
        except Exception as e:
            logger.error(f"Error transcribing with Vosk: {e}")
            raise

class WhisperSTT(SpeechToText):
    """Online STT using OpenAI Whisper."""
    
    def __init__(self, api_key: str = None):
        """Initialize Whisper STT."""
        try:
            import openai
            self.openai = openai
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
            if self.api_key:
                openai.api_key = self.api_key
            logger.info("Whisper STT initialized")
        except ImportError:
            logger.error("OpenAI not installed. Install with: pip install openai")
            raise
    
    def transcribe(self, audio_path: str) -> Tuple[str, str, float]:
        """Transcribe audio using Whisper."""
        try:
            if not self.api_key:
                raise ValueError("OpenAI API key not set")
            
            # Placeholder implementation
            # In production, use actual Whisper API
            logger.info(f"Transcribing {audio_path} with Whisper")
            return ("Transcribed text", "en", 0.95)
        except Exception as e:
            logger.error(f"Error transcribing with Whisper: {e}")
            raise

class Pyttsx3TTS(TextToSpeech):
    """Offline TTS using pyttsx3."""
    
    def __init__(self):
        """Initialize pyttsx3 TTS."""
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)  # Speed
            self.engine.setProperty('volume', 0.8)
            logger.info("pyttsx3 TTS initialized")
        except Exception as e:
            logger.error(f"Error initializing pyttsx3: {e}")
            raise
    
    def synthesize(self, text: str, language: str = "en") -> str:
        """Synthesize text to speech using pyttsx3."""
        try:
            output_path = settings.logs_path / f"audio_{id(text)}.wav"
            
            # Set voice based on language
            voices = self.engine.getProperty('voices')
            if language == "hi":
                # Use first available voice (usually male)
                if voices:
                    self.engine.setProperty('voice', voices[0].id)
            
            self.engine.save_to_file(text, str(output_path))
            self.engine.runAndWait()
            
            logger.info(f"Audio synthesized to {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"Error synthesizing with pyttsx3: {e}")
            raise

class CoquiTTS(TextToSpeech):
    """Offline TTS using Coqui TTS."""
    
    def __init__(self):
        """Initialize Coqui TTS."""
        try:
            from TTS.api import TTS
            self.tts = TTS(model_name=settings.TTS_MODEL, gpu=False)
            logger.info("Coqui TTS initialized")
        except ImportError:
            logger.error("TTS not installed. Install with: pip install TTS")
            raise
        except Exception as e:
            logger.error(f"Error initializing Coqui TTS: {e}")
            raise
    
    def synthesize(self, text: str, language: str = "en") -> str:
        """Synthesize text to speech using Coqui TTS."""
        try:
            output_path = settings.logs_path / f"audio_{id(text)}.wav"
            self.tts.tts_to_file(text=text, file_path=str(output_path))
            logger.info(f"Audio synthesized to {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"Error synthesizing with Coqui: {e}")
            raise

class LanguageDetector:
    """Detect language from text."""
    
    @staticmethod
    def detect_language(text: str) -> str:
        """Detect language of text.
        
        Returns:
            Language code (en, hi, etc.)
        """
        try:
            results = detect_langs(text)
            if results:
                lang_code = results[0].lang
                
                # Map language codes to supported ones
                lang_map = {
                    'en': 'en',
                    'hi': 'hi',
                    # Add more mappings as needed
                }
                
                return lang_map.get(lang_code, 'en')
            return 'en'
        except Exception as e:
            logger.error(f"Error detecting language: {e}")
            return 'en'
    
    @staticmethod
    def is_hinglish(text: str) -> bool:
        """Detect if text is Hinglish (mixed Hindi-English)."""
        try:
            # Count English and Hindi characters
            english_chars = sum(1 for c in text if ord(c) < 128)
            devanagari_chars = sum(1 for c in text if 0x0900 <= ord(c) <= 0x097F)
            
            # If both are present, it's likely Hinglish
            return english_chars > 0 and devanagari_chars > 0
        except Exception as e:
            logger.error(f"Error detecting Hinglish: {e}")
            return False

class SpeechProcessor:
    """Main speech processor combining STT and TTS."""
    
    def __init__(self, offline_mode: bool = True):
        """Initialize speech processor.
        
        Args:
            offline_mode: Use offline models if True
        """
        self.offline_mode = offline_mode
        
        # Initialize TTS
        try:
            self.tts = Pyttsx3TTS()
        except Exception as e:
            logger.error(f"Failed to initialize TTS: {e}")
            self.tts = None
        
        # Initialize STT
        if offline_mode:
            try:
                self.stt = VoskSTT()
            except Exception as e:
                logger.warning(f"Failed to initialize offline STT: {e}")
                self.stt = None
        else:
            try:
                self.stt = WhisperSTT()
            except Exception as e:
                logger.warning(f"Failed to initialize online STT: {e}")
                self.stt = None
    
    def text_to_speech(self, text: str, language: str = "en") -> Optional[str]:
        """Convert text to speech."""
        if not self.tts:
            logger.warning("TTS not available")
            return None
        
        try:
            return self.tts.synthesize(text, language)
        except Exception as e:
            logger.error(f"Error in TTS: {e}")
            return None
    
    def speech_to_text(self, audio_path: str) -> Optional[Tuple[str, str, float]]:
        """Convert speech to text."""
        if not self.stt:
            logger.warning("STT not available")
            return None
        
        try:
            return self.stt.transcribe(audio_path)
        except Exception as e:
            logger.error(f"Error in STT: {e}")
            return None
