"""
Adaptive Learning System
Integrates emotion classification (ML) and teaching strategy selection (RL)
"""

import numpy as np
from .emotion_classifier import EmotionClassifier, EMOTION_LABELS, EMOTION_TO_ID
from .rl_agent import QLearningAgent, ACTION_LABELS, PERFORMANCE_LEVELS, RewardFunction


class AdaptiveLearningSystem:
    """
    Complete system combining emotion inference and RL-based strategy selection.
    """
    
    def __init__(self, emotion_classifier=None, rl_agent=None):
        """
        Initialize the adaptive learning system.
        
        Args:
            emotion_classifier: EmotionClassifier instance
            rl_agent: QLearningAgent instance
        """
        self.emotion_classifier = emotion_classifier or EmotionClassifier()
        self.rl_agent = rl_agent or QLearningAgent()
        self.reward_function = RewardFunction()
        
        # State tracking for reward calculation
        self.prev_accuracy = 0.5
        self.prev_emotion = "Engaged"
        self.prev_performance = "Medium"
    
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
            explore: if True, use epsilon-greedy; if False, use greedy
        
        Returns:
            dict with keys:
                - emotion: str (emotion label)
                - emotion_proba: dict (emotion probabilities)
                - action: str (selected teaching action)
                - action_id: int
                - performance_level: str
                - reasoning: str (brief explanation)
        """
        # Safely extract accuracy
        accuracy = float(interaction_data.get('accuracy', 0.5))
        accuracy = np.clip(accuracy, 0.0, 1.0)
        
        # Step 1: Infer emotion
        emotion, emotion_proba = self.emotion_classifier.predict(
            interaction_data, 
            return_proba=True
        )
        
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
            accuracy
        )
        
        return {
            'emotion': emotion,
            'emotion_proba': emotion_proba,
            'action': action_name,
            'action_id': action_id,
            'performance_level': performance_level,
            'reasoning': reasoning
        }
    
    def _generate_reasoning(self, emotion, performance_level, emotion_proba, accuracy):
        """Generate human-readable explanation for the prediction."""
        # Find most confident emotion
        most_confident = max(emotion_proba.items(), key=lambda x: x[1])
        
        reasoning = (
            f"Student appears {emotion.lower()} "
            f"(confidence: {most_confident[1]:.1%}) "
            f"with {performance_level.lower()} performance (accuracy: {accuracy:.1%}). "
        )
        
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
