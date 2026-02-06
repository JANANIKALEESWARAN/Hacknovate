"""
Emotion-Aware Adaptive Learning System
ML + RL integrated backend for intelligent tutoring

Enhanced Features (v1.1.0):
- Text-based sentiment analysis
- Configurable behavioral patterns for real data
- Extended feature support
"""

from .emotion_classifier import EmotionClassifier, EMOTION_LABELS
from .rl_agent import QLearningAgent, ACTION_LABELS, RewardFunction
from .learning_system import AdaptiveLearningSystem
from .text_sentiment import TextSentimentAnalyzer, analyze_text
from .pattern_config import PatternConfiguration, RealDataPatternLearner, EmotionPattern

__version__ = "1.1.0"
__all__ = [
    # Core components
    'EmotionClassifier',
    'QLearningAgent',
    'RewardFunction',
    'AdaptiveLearningSystem',
    'EMOTION_LABELS',
    'ACTION_LABELS',
    # New: Text sentiment
    'TextSentimentAnalyzer',
    'analyze_text',
    # New: Pattern configuration
    'PatternConfiguration',
    'RealDataPatternLearner',
    'EmotionPattern'
]
