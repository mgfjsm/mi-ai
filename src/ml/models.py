"""
ML models for intent recognition and command classification.
"""

from typing import List, Dict, Tuple, Optional
import json
import pickle
from pathlib import Path
from loguru import logger
from configs.settings import settings
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

class IntentRecognizer:
    """Intent recognition using ML."""
    
    # Define known intents
    INTENTS = {
        "file_operation": ["open", "create", "delete", "save", "copy", "move"],
        "system_control": ["shutdown", "restart", "sleep", "lock", "unlock"],
        "browser": ["open browser", "search", "navigate", "visit"],
        "media": ["play", "pause", "stop", "next", "previous", "mute"],
        "notification": ["remind", "alarm", "notify", "alert"],
        "automation": ["automate", "schedule", "repeat", "execute"],
        "query": ["what", "how", "when", "where", "who", "why", "tell", "ask"],
        "settings": ["settings", "preferences", "configure", "change"],
        "help": ["help", "assist", "guide", "tutorial"],
        "unknown": []
    }
    
    def __init__(self):
        """Initialize intent recognizer."""
        self.model = None
        self.vectorizer = None
        self.load_or_train_model()
    
    def load_or_train_model(self):
        """Load model if exists, otherwise train."""
        model_path = settings.models_path / "intent_model.pkl"
        vectorizer_path = settings.models_path / "intent_vectorizer.pkl"
        
        if model_path.exists() and vectorizer_path.exists():
            try:
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                with open(vectorizer_path, 'rb') as f:
                    self.vectorizer = pickle.load(f)
                logger.info("Loaded pre-trained intent model")
                return
            except Exception as e:
                logger.warning(f"Failed to load model: {e}")
        
        # Train new model
        self.train_model()
    
    def train_model(self):
        """Train intent recognition model."""
        try:
            # Generate training data from intents
            X_train = []
            y_train = []
            
            for intent, keywords in self.INTENTS.items():
                for keyword in keywords:
                    X_train.append(keyword)
                    y_train.append(intent)
            
            if not X_train:
                logger.warning("No training data available")
                return
            
            # Create pipeline
            self.vectorizer = TfidfVectorizer(lowercase=True, stop_words='english')
            self.model = MultinomialNB()
            
            # Train
            X_vectorized = self.vectorizer.fit_transform(X_train)
            self.model.fit(X_vectorized, y_train)
            
            # Save model
            model_path = settings.models_path / "intent_model.pkl"
            vectorizer_path = settings.models_path / "intent_vectorizer.pkl"
            
            with open(model_path, 'wb') as f:
                pickle.dump(self.model, f)
            with open(vectorizer_path, 'wb') as f:
                pickle.dump(self.vectorizer, f)
            
            logger.info("Trained and saved intent model")
        except Exception as e:
            logger.error(f"Error training intent model: {e}")
    
    def recognize(self, text: str) -> Tuple[str, float]:
        """Recognize intent from text.
        
        Returns:
            Tuple of (intent, confidence)
        """
        if not self.model or not self.vectorizer:
            return ("unknown", 0.0)
        
        try:
            # Vectorize input
            X = self.vectorizer.transform([text.lower()])
            
            # Predict
            intent = self.model.predict(X)[0]
            probabilities = self.model.predict_proba(X)[0]
            confidence = float(np.max(probabilities))
            
            logger.info(f"Intent recognized: {intent} ({confidence:.2f})")
            return (intent, confidence)
        except Exception as e:
            logger.error(f"Error recognizing intent: {e}")
            return ("unknown", 0.0)
    
    def extract_features(self, text: str) -> Dict:
        """Extract features from command text."""
        return {
            "length": len(text),
            "word_count": len(text.split()),
            "has_numbers": any(c.isdigit() for c in text),
            "has_special_chars": any(not c.isalnum() and c != ' ' for c in text),
            "text": text.lower()
        }

class BehaviorAnalyzer:
    """Analyze user behavior for pattern detection."""
    
    def __init__(self):
        """Initialize behavior analyzer."""
        self.patterns = {}
    
    def analyze(self, commands: List[Dict]) -> Dict:
        """Analyze command patterns.
        
        Args:
            commands: List of command dictionaries
        
        Returns:
            Dictionary of analyzed patterns
        """
        analysis = {
            "total_commands": len(commands),
            "unique_intents": set(),
            "intent_frequencies": {},
            "time_patterns": {},
            "suggested_automations": []
        }
        
        for cmd in commands:
            intent = cmd.get("intent", "unknown")
            analysis["unique_intents"].add(intent)
            analysis["intent_frequencies"][intent] = analysis["intent_frequencies"].get(intent, 0) + 1
        
        # Find frequently occurring intents for automation suggestions
        for intent, count in analysis["intent_frequencies"].items():
            if count >= 3:  # Threshold
                analysis["suggested_automations"].append({
                    "intent": intent,
                    "frequency": count,
                    "suggestion": f"Automate {intent} commands"
                })
        
        analysis["unique_intents"] = list(analysis["unique_intents"])
        
        return analysis

class CommandClassifier:
    """Classify and validate commands."""
    
    @staticmethod
    def classify(text: str) -> Dict:
        """Classify command."""
        recognizer = IntentRecognizer()
        intent, confidence = recognizer.recognize(text)
        features = recognizer.extract_features(text)
        
        return {
            "text": text,
            "intent": intent,
            "confidence": confidence,
            "features": features,
            "valid": confidence > 0.3  # Confidence threshold
        }
    
    @staticmethod
    def validate_command(text: str) -> bool:
        """Validate if text is a valid command."""
        if not text or len(text.strip()) == 0:
            return False
        
        if len(text) > 1000:  # Max length check
            return False
        
        return True
