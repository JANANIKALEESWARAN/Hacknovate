"""
Emotion Classifier using scikit-learn RandomForest
This module provides emotion inference from student interaction features.
Emotion labels: 0=Engaged, 1=Confused, 2=Frustrated, 3=Bored

Enhanced Features:
- Text-based sentiment analysis integration
- Configurable behavioral patterns for real data
- Extended feature set support
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import pickle
from pathlib import Path
from typing import Dict, List, Optional, Union, Any

# Import text sentiment analyzer (optional)
try:
    from .text_sentiment import TextSentimentAnalyzer
    TEXT_SENTIMENT_AVAILABLE = True
except ImportError:
    try:
        from text_sentiment import TextSentimentAnalyzer
        TEXT_SENTIMENT_AVAILABLE = True
    except ImportError:
        TEXT_SENTIMENT_AVAILABLE = False
        TextSentimentAnalyzer = None


# Emotion constants
EMOTION_LABELS = {
    0: "Engaged",
    1: "Confused",
    2: "Frustrated",
    3: "Bored"
}

EMOTION_TO_ID = {v: k for k, v in EMOTION_LABELS.items()}


class EmotionClassifier:
    """
    Predicts student emotional state from interaction features.
    
    Core Features (always required):
        - accuracy: float (0.0-1.0)
        - avg_time_per_question: float (seconds)
        - skip_count: int
        - hint_count: int
        - attempt_count: int (optional, defaults to 1)
    
    Extended Features (optional, for enhanced prediction):
        - text: str (student's text input for sentiment analysis)
        - text_polarity: float (-1 to 1, pre-computed sentiment)
        - text_subjectivity: float (0 to 1)
        - mouse_movement_intensity: float (optional)
        - response_consistency: float (optional)
    """
    
    # Feature configuration
    CORE_FEATURES = ['accuracy', 'avg_time_per_question', 'skip_count', 'hint_count', 'attempt_count']
    TEXT_FEATURES = ['text_polarity', 'text_subjectivity', 'text_confidence',
                     'text_confused_signal', 'text_frustrated_signal', 'text_bored_signal']
    EXTENDED_FEATURES = ['mouse_movement_intensity', 'response_consistency', 'session_duration']
    
    def __init__(self, model_type='randomforest', random_state=42, 
                 use_text_features=True, use_extended_features=False):
        """
        Initialize the emotion classifier.
        
        Args:
            model_type: 'randomforest' or 'logistic_regression'
            random_state: for reproducibility
            use_text_features: whether to include text sentiment features
            use_extended_features: whether to include extended behavioral features
        """
        self.model_type = model_type
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.model = None
        self.is_fitted = False
        
        # Feature configuration
        self.use_text_features = use_text_features and TEXT_SENTIMENT_AVAILABLE
        self.use_extended_features = use_extended_features
        self.feature_names = self._build_feature_names()
        
        # Text sentiment analyzer
        self.text_analyzer = TextSentimentAnalyzer() if self.use_text_features else None
        
        # Initialize the chosen model
        if model_type == 'randomforest':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                random_state=random_state,
                n_jobs=-1
            )
        elif model_type == 'logistic_regression':
            self.model = LogisticRegression(
                max_iter=1000,
                random_state=random_state
            )
        else:
            raise ValueError(f"Unsupported model_type: {model_type}")
    
    def _build_feature_names(self) -> List[str]:
        """Build list of feature names based on configuration."""
        features = self.CORE_FEATURES.copy()
        if self.use_text_features:
            features.extend(self.TEXT_FEATURES)
        if self.use_extended_features:
            features.extend(self.EXTENDED_FEATURES)
        return features
    
    def _prepare_features(self, data: Union[Dict, List[Dict]]) -> np.ndarray:
        """
        Extract and normalize features from raw interaction data.
        
        Args:
            data: dict with keys 'accuracy', 'avg_time_per_question', 
                  'skip_count', 'hint_count', 'attempt_count' (optional)
                  Can also include 'text' for sentiment analysis or
                  pre-computed text features.
        
        Returns:
            np.ndarray of shape (1, n_features) or (n_samples, n_features)
        """
        # Handle both single samples and batches
        if isinstance(data, dict):
            data = [data]
        
        features_list = []
        for sample in data:
            # Extract core features with safe defaults
            accuracy = float(sample.get('accuracy', 0.0))
            avg_time = float(sample.get('avg_time_per_question', 0.0))
            skip_count = int(sample.get('skip_count', 0))
            hint_count = int(sample.get('hint_count', 0))
            attempt_count = int(sample.get('attempt_count', 1))
            
            # Ensure valid ranges
            accuracy = np.clip(accuracy, 0.0, 1.0)
            skip_count = max(0, skip_count)
            hint_count = max(0, hint_count)
            attempt_count = max(1, attempt_count)
            
            # Build core feature vector
            features = [accuracy, avg_time, skip_count, hint_count, attempt_count]
            
            # Add text features if enabled
            if self.use_text_features:
                text_features = self._extract_text_features(sample)
                features.extend(text_features)
            
            # Add extended features if enabled
            if self.use_extended_features:
                extended_features = self._extract_extended_features(sample)
                features.extend(extended_features)
            
            features_list.append(np.array(features))
        
        return np.array(features_list)
    
    def _extract_text_features(self, sample: Dict) -> List[float]:
        """
        Extract text sentiment features from sample.
        
        Args:
            sample: Dict containing either 'text' or pre-computed text features
            
        Returns:
            List of text feature values
        """
        # Check for pre-computed features first
        if 'text_polarity' in sample:
            return [
                float(sample.get('text_polarity', 0.0)),
                float(sample.get('text_subjectivity', 0.5)),
                float(sample.get('text_confidence', 0.0)),
                float(sample.get('text_confused_signal', 0.0)),
                float(sample.get('text_frustrated_signal', 0.0)),
                float(sample.get('text_bored_signal', 0.0))
            ]
        
        # Analyze text if provided and analyzer is available
        if 'text' in sample and sample['text'] and self.text_analyzer:
            text = str(sample['text'])
            features = self.text_analyzer.extract_features(text)
            return [
                features.get('text_polarity', 0.0),
                features.get('text_subjectivity', 0.5),
                features.get('text_confidence', 0.0),
                features.get('text_confused_signal', 0.0),
                features.get('text_frustrated_signal', 0.0),
                features.get('text_bored_signal', 0.0)
            ]
        
        # Default neutral text features
        return [0.0, 0.5, 0.0, 0.0, 0.0, 0.0]
    
    def _extract_extended_features(self, sample: Dict) -> List[float]:
        """
        Extract extended behavioral features from sample.
        
        Args:
            sample: Dict containing extended feature values
            
        Returns:
            List of extended feature values
        """
        return [
            float(sample.get('mouse_movement_intensity', 0.5)),
            float(sample.get('response_consistency', 0.5)),
            float(sample.get('session_duration', 0.5))
        ]
    
    def train(self, X_train, y_train):
        """
        Train the emotion classifier.
        
        Args:
            X_train: numpy array or list of feature dicts (n_samples, n_features)
            y_train: numpy array of emotion labels (n_samples,)
        """
        # Prepare features
        if isinstance(X_train, list) and isinstance(X_train[0], dict):
            X_train = self._prepare_features(X_train)
        else:
            X_train = np.array(X_train)
        
        y_train = np.array(y_train)
        
        # Normalize features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_fitted = True
    
    def predict(self, data, return_proba=False):
        """
        Predict emotion for given interaction features.
        
        Args:
            data: dict or list of dicts with interaction features
            return_proba: if True, also return class probabilities
        
        Returns:
            emotion_label: str (e.g., "Engaged")
            probabilities: dict {emotion_name: probability} if return_proba=True
        """
        if not self.is_fitted:
            raise RuntimeError("Model must be trained before prediction")
        
        # Prepare features
        X = self._prepare_features(data)
        X_scaled = self.scaler.transform(X)
        
        # Make prediction
        prediction = self.model.predict(X_scaled)[0]
        emotion_name = EMOTION_LABELS[prediction]
        
        if return_proba:
            proba = self.model.predict_proba(X_scaled)[0]
            probabilities = {
                EMOTION_LABELS[i]: float(proba[i]) 
                for i in range(len(EMOTION_LABELS))
            }
            return emotion_name, probabilities
        
        return emotion_name
    
    def predict_batch(self, data_list):
        """
        Predict emotions for multiple samples.
        
        Args:
            data_list: list of dicts with interaction features
        
        Returns:
            list of emotion labels
        """
        if not self.is_fitted:
            raise RuntimeError("Model must be trained before prediction")
        
        X = self._prepare_features(data_list)
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        return [EMOTION_LABELS[pred] for pred in predictions]
    
    def get_feature_importance(self):
        """
        Get feature importance scores (for RandomForest) or coefficients (for LogisticRegression).
        
        Returns:
            dict mapping feature names to importance scores
        """
        if not self.is_fitted:
            raise RuntimeError("Model must be trained before getting feature importance")
        
        if self.model_type == 'randomforest':
            importances = self.model.feature_importances_
        else:  # logistic_regression
            # Use absolute coefficients for logistic regression
            importances = np.abs(self.model.coef_[0])
        
        return {name: float(score) for name, score in zip(self.feature_names, importances)}
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for sentiment and emotion signals.
        
        Args:
            text: Student's text input
            
        Returns:
            Dict with sentiment analysis results
        """
        if not self.text_analyzer:
            return {'error': 'Text analysis not available'}
        
        return {
            'sentiment': self.text_analyzer.analyze_sentiment(text),
            'emotions': self.text_analyzer.detect_emotion_signals(text),
            'features': self.text_analyzer.extract_features(text)
        }
    
    def save(self, filepath):
        """Save model, scaler, and metadata to disk."""
        if not self.is_fitted:
            raise RuntimeError("Cannot save unfitted model")
        
        checkpoint = {
            'model': self.model,
            'scaler': self.scaler,
            'model_type': self.model_type,
            'is_fitted': self.is_fitted,
            'use_text_features': self.use_text_features,
            'use_extended_features': self.use_extended_features,
            'feature_names': self.feature_names
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(checkpoint, f)
    
    @staticmethod
    def load(filepath):
        """Load model, scaler, and metadata from disk."""
        with open(filepath, 'rb') as f:
            checkpoint = pickle.load(f)
        
        classifier = EmotionClassifier(
            model_type=checkpoint['model_type'],
            use_text_features=checkpoint.get('use_text_features', False),
            use_extended_features=checkpoint.get('use_extended_features', False)
        )
        classifier.model = checkpoint['model']
        classifier.scaler = checkpoint['scaler']
        classifier.is_fitted = checkpoint['is_fitted']
        classifier.feature_names = checkpoint.get('feature_names', classifier.CORE_FEATURES)
        
        return classifier
