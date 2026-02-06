"""
Adaptive Learning System
Integrates emotion classification (ML) and teaching strategy selection (RL)

Enhanced with:
- Text sentiment analysis integration
- Configurable behavioral patterns
- Support for real student data
"""

import numpy as np
from typing import Dict, Any, Optional, List
from .emotion_classifier import EmotionClassifier, EMOTION_LABELS, EMOTION_TO_ID
from .rl_agent import QLearningAgent, ACTION_LABELS, PERFORMANCE_LEVELS, RewardFunction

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


class AdaptiveLearningSystem:
    """
    Complete system combining emotion inference and RL-based strategy selection.
    
    Enhanced Features:
    - Text sentiment analysis for emotional context
    - Configurable behavioral patterns
    - Support for extended feature sets
    """
    
    def __init__(self, emotion_classifier=None, rl_agent=None, use_text_analysis=True):
        """
        Initialize the adaptive learning system.
        
        Args:
            emotion_classifier: EmotionClassifier instance
            rl_agent: QLearningAgent instance
            use_text_analysis: Whether to use text sentiment for enhanced prediction
        """
        self.emotion_classifier = emotion_classifier or EmotionClassifier()
        self.rl_agent = rl_agent or QLearningAgent()
        self.reward_function = RewardFunction()
        
        # Text sentiment analyzer
        self.use_text_analysis = use_text_analysis and TEXT_SENTIMENT_AVAILABLE
        self.text_analyzer = TextSentimentAnalyzer() if self.use_text_analysis else None
        
        # State tracking for reward calculation
        self.prev_accuracy = 0.5
        self.prev_emotion = "Engaged"
        self.prev_performance = "Medium"
        self.prev_text_sentiment = 0.0
    
    def _determine_performance_level(self, accuracy):
        """
        Classify performance level based on accuracy.
        
        Args:
            accuracy: float (0-1)
        
        Returns:
            str: "Low", "Medium", or "High"
        """
        if accuracy < 0.5:
            return "Low"
        elif accuracy < 0.75:
            return "Medium"
        else:
            return "High"
    
    def predict_and_act(self, interaction_data, explore=True):
        """
        Main prediction pipeline: infer emotion and select teaching action.
        
        Args:
            interaction_data: dict with keys
                - accuracy: float (0-1)
                - avg_time_per_question: float (seconds)
                - skip_count: int
                - hint_count: int
                - attempt_count: int (optional)
                - text: str (optional, for sentiment analysis)
            explore: if True, use epsilon-greedy; if False, use greedy
        
        Returns:
            dict with keys:
                - emotion: str (emotion label)
                - emotion_proba: dict (emotion probabilities)
                - action: str (selected teaching action)
                - action_id: int
                - performance_level: str
                - reasoning: str (brief explanation)
                - text_sentiment: dict (if text was provided)
        """
        # Safely extract accuracy
        accuracy = float(interaction_data.get('accuracy', 0.5))
        accuracy = np.clip(accuracy, 0.0, 1.0)
        
        # Analyze text if provided
        text_sentiment = None
        if self.use_text_analysis and 'text' in interaction_data and interaction_data['text']:
            text = str(interaction_data['text'])
            text_sentiment = self.text_analyzer.analyze_sentiment(text)
            text_emotions = self.text_analyzer.detect_emotion_signals(text)
            
            # Add text features to interaction data for classifier
            text_features = self.text_analyzer.extract_features(text)
            interaction_data = {**interaction_data, **text_features}
        
        # Step 1: Infer emotion
        emotion, emotion_proba = self.emotion_classifier.predict(
            interaction_data, 
            return_proba=True
        )
        
        # Adjust emotion based on text sentiment if available
        if text_sentiment and text_emotions:
            emotion = self._adjust_emotion_with_text(emotion, emotion_proba, text_emotions, text_sentiment)
        
        # Step 2: Determine performance level
        performance_level = self._determine_performance_level(accuracy)
        
        # Step 3: Select teaching action
        action_id = self.rl_agent.select_action(emotion, performance_level, explore=explore)
        action_name = ACTION_LABELS[action_id]
        
        # Step 4: Generate reasoning explanation
        reasoning = self._generate_reasoning(
            emotion, 
            performance_level, 
            emotion_proba,
            accuracy,
            text_sentiment
        )
        
        result = {
            'emotion': emotion,
            'emotion_proba': emotion_proba,
            'action': action_name,
            'action_id': action_id,
            'performance_level': performance_level,
            'reasoning': reasoning
        }
        
        if text_sentiment:
            result['text_sentiment'] = text_sentiment
        
        return result
    
    def _adjust_emotion_with_text(self, predicted_emotion: str, emotion_proba: Dict, 
                                   text_emotions: Dict, text_sentiment: Dict) -> str:
        """
        Adjust predicted emotion using text analysis signals.
        
        If text strongly indicates a different emotion, consider adjusting.
        """
        # Find strongest text emotion signal
        max_text_emotion = max(text_emotions.items(), key=lambda x: x[1])
        text_emotion_name = max_text_emotion[0].capitalize()
        text_emotion_strength = max_text_emotion[1]
        
        # Only adjust if text signal is strong (>0.5) and different from predicted
        if text_emotion_strength > 0.5 and text_emotion_name != predicted_emotion:
            predicted_confidence = emotion_proba.get(predicted_emotion, 0)
            
            # If text signal is stronger than behavioral prediction, prefer text
            if text_emotion_strength > predicted_confidence:
                return text_emotion_name
        
        return predicted_emotion
    
    def _generate_reasoning(self, emotion, performance_level, emotion_proba, accuracy, text_sentiment=None):
        """Generate human-readable explanation for the prediction."""
        # Find most confident emotion
        most_confident = max(emotion_proba.items(), key=lambda x: x[1])
        
        reasoning = (
            f"Student appears {emotion.lower()} "
            f"(confidence: {most_confident[1]:.1%}) "
            f"with {performance_level.lower()} performance (accuracy: {accuracy:.1%}). "
        )
        
        # Add text sentiment context if available
        if text_sentiment:
            polarity = text_sentiment.get('polarity', 0)
            if polarity > 0.3:
                reasoning += "Text sentiment is positive. "
            elif polarity < -0.3:
                reasoning += "Text sentiment indicates frustration or confusion. "
        
        # Add action-specific rationale
        if emotion == "Confused":
            reasoning += "Showing hints to clarify concepts."
        elif emotion == "Frustrated":
            reasoning += "Reducing difficulty and providing encouragement."
        elif emotion == "Bored":
            reasoning += "Suggesting a challenge increase or topic shift."
        else:  # Engaged
            reasoning += "Continuing current learning pace."
        
        return reasoning
    
    def update_from_feedback(self, 
                            prev_interaction=None,
                            action_taken=None,
                            new_interaction=None,
                            skip_count=0,
                            prev_data=None,
                            action_id=None,
                            new_data=None):
        """
        Update RL agent based on student feedback after action.
        
        Args:
            prev_interaction/prev_data: dict with previous interaction features
            action_taken/action_id: int (action ID that was taken)
            new_interaction/new_data: dict with new interaction features
            skip_count: int (number of skips in this episode)
        """
        # Handle parameter name variations for API compatibility
        if prev_data is not None:
            prev_interaction = prev_data
        if action_id is not None:
            action_taken = action_id
        if new_data is not None:
            new_interaction = new_data
        # Previous state
        prev_accuracy = float(prev_interaction.get('accuracy', 0.5))
        prev_emotion = self.emotion_classifier.predict(prev_interaction)
        prev_performance = self._determine_performance_level(prev_accuracy)
        
        # Current state
        curr_accuracy = float(new_interaction.get('accuracy', 0.5))
        curr_emotion = self.emotion_classifier.predict(new_interaction)
        curr_performance = self._determine_performance_level(curr_accuracy)
        
        # Calculate reward
        emotion_to_id = EMOTION_TO_ID
        reward = self.reward_function.calculate_reward(
            prev_accuracy,
            curr_accuracy,
            prev_emotion,
            curr_emotion,
            skip_count,
            emotion_to_id
        )
        
        # Update Q-table
        self.rl_agent.update_q_value(
            emotion=prev_emotion,
            performance_level=prev_performance,
            action=action_taken,
            reward=reward,
            next_emotion=curr_emotion,
            next_performance_level=curr_performance,
            done=False
        )
        
        # Update internal state for next prediction
        self.prev_accuracy = curr_accuracy
        self.prev_emotion = curr_emotion
        self.prev_performance = curr_performance
        
        return reward
