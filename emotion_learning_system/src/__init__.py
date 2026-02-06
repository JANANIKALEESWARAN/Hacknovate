"""
Emotion-Aware Adaptive Learning System
ML + RL integrated backend for intelligent tutoring
"""

from .emotion_classifier import EmotionClassifier, EMOTION_LABELS
from .rl_agent import QLearningAgent, ACTION_LABELS, RewardFunction
from .learning_system import AdaptiveLearningSystem

__version__ = "1.0.0"
__all__ = [
    'EmotionClassifier',
    'QLearningAgent',
    'RewardFunction',
    'AdaptiveLearningSystem',
    'EMOTION_LABELS',
    'ACTION_LABELS'
]
