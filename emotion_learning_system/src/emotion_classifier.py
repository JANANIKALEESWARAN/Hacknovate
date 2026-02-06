"""
Emotion Classifier using scikit-learn RandomForest
This module provides emotion inference from student interaction features.
Emotion labels: 0=Engaged, 1=Confused, 2=Frustrated, 3=Bored
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import pickle
from pathlib import Path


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
    
    Features:
        - accuracy: float (0.0-1.0)
        - avg_time_per_question: float (seconds)
        - skip_count: int
        - hint_count: int
        - attempt_count: int (optional, defaults to 1)
    """
    
    def __init__(self, model_type='randomforest', random_state=42):
        """
        Initialize the emotion classifier.
        
        Args:
            model_type: 'randomforest' or 'logistic_regression'
            random_state: for reproducibility
        """
        self.model_type = model_type
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.model = None
        self.is_fitted = False
        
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
    
    def _prepare_features(self, data):
        """
        Extract and normalize features from raw interaction data.
        
        Args:
            data: dict with keys 'accuracy', 'avg_time_per_question', 
                  'skip_count', 'hint_count', 'attempt_count' (optional)
        
        Returns:
            np.ndarray of shape (1, n_features) or (n_samples, n_features)
        """
        # Handle both single samples and batches
        if isinstance(data, dict):
            data = [data]
        
        features_list = []
        for sample in data:
            # Extract features with safe defaults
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
            
            # Build feature vector: [accuracy, avg_time, skip_count, hint_count, attempt_count]
            features = np.array([
                accuracy,
                avg_time,
                skip_count,
                hint_count,
                attempt_count
            ])
            features_list.append(features)
        
        return np.array(features_list)
    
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
        
        feature_names = [
            'accuracy',
            'avg_time_per_question',
            'skip_count',
            'hint_count',
            'attempt_count'
        ]
        
        if self.model_type == 'randomforest':
            importances = self.model.feature_importances_
        else:  # logistic_regression
            # Use absolute coefficients for logistic regression
            importances = np.abs(self.model.coef_[0])
        
        return {name: float(score) for name, score in zip(feature_names, importances)}
    
    def save(self, filepath):
        """Save model, scaler, and metadata to disk."""
        if not self.is_fitted:
            raise RuntimeError("Cannot save unfitted model")
        
        checkpoint = {
            'model': self.model,
            'scaler': self.scaler,
            'model_type': self.model_type,
            'is_fitted': self.is_fitted
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(checkpoint, f)
    
    @staticmethod
    def load(filepath):
        """Load model, scaler, and metadata from disk."""
        with open(filepath, 'rb') as f:
            checkpoint = pickle.load(f)
        
        classifier = EmotionClassifier(model_type=checkpoint['model_type'])
        classifier.model = checkpoint['model']
        classifier.scaler = checkpoint['scaler']
        classifier.is_fitted = checkpoint['is_fitted']
        
        return classifier
