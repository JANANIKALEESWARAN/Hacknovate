"""
Q-Learning Reinforcement Learning Agent for Adaptive Teaching Strategies
This module implements tabular Q-learning with epsilon-greedy exploration.

State: (emotion, performance_level)
Actions: 0=Show Hint, 1=Reduce Difficulty, 2=Encourage, 3=Continue Normal
"""

import numpy as np
from collections import defaultdict
import json
from pathlib import Path


# Action constants
ACTION_LABELS = {
    0: "Show Hint",
    1: "Reduce Difficulty",
    2: "Encourage / Motivation",
    3: "Continue Normal Learning"
}

ACTION_TO_ID = {v: k for k, v in ACTION_LABELS.items()}

# Emotion mapping for Q-learning
EMOTION_TO_ID = {
    "Engaged": 0,
    "Confused": 1,
    "Frustrated": 2,
    "Bored": 3
}

# Performance level constants
PERFORMANCE_LEVELS = {
    'Low': 0,
    'Medium': 1,
    'High': 2
}

PERFORMANCE_ID_TO_LABEL = {v: k for k, v in PERFORMANCE_LEVELS.items()}


class RewardFunction:
    """
    Defines rewards for transitions in the adaptive learning environment.
    Rewards encourage:
    - Improved accuracy
    - Reduced frustration/confusion
    - Reduced unnecessary hints and skips
    """
    
    def __init__(self, 
                 accuracy_improvement_weight=2.0,
                 emotion_improvement_weight=1.5,
                 skip_penalty_weight=0.5):
        """
        Initialize reward function parameters.
        
        Args:
            accuracy_improvement_weight: reward multiplier for accuracy gains
            emotion_improvement_weight: reward for emotional state improvement
            skip_penalty_weight: penalty for continued skips
        """
        self.accuracy_improvement_weight = accuracy_improvement_weight
        self.emotion_improvement_weight = emotion_improvement_weight
        self.skip_penalty_weight = skip_penalty_weight
    
    def calculate_reward(self, 
                        prev_accuracy, 
                        curr_accuracy,
                        prev_emotion,
                        curr_emotion,
                        skip_count,
                        emotion_labels):
        """
        Calculate reward based on student progress and emotional state.
        
        Args:
            prev_accuracy: previous accuracy score (0-1)
            curr_accuracy: current accuracy score (0-1)
            prev_emotion: previous emotion label (string)
            curr_emotion: current emotion label (string)
            skip_count: number of skips in this session
            emotion_labels: dict of emotion names to indices
        
        Returns:
            float: reward value
        """
        reward = 0.0
        
        # Reward for accuracy improvement
        accuracy_delta = curr_accuracy - prev_accuracy
        if accuracy_delta > 0:
            reward += accuracy_delta * self.accuracy_improvement_weight
        elif accuracy_delta < 0:
            reward -= abs(accuracy_delta) * 0.5  # Small penalty for accuracy drop
        
        # Reward for emotional improvement
        # Negative emotions (Confused=1, Frustrated=2) should transition to Engaged (0) or Bored (3)
        emotion_order = ["Engaged", "Confused", "Frustrated", "Bored"]
        
        # Moving towards Engaged is good, away from negative emotions is good
        prev_emotion_distance = emotion_labels.get(prev_emotion, 0)
        curr_emotion_distance = emotion_labels.get(curr_emotion, 0)
        
        # If moving towards Engaged (lower indices)
        if curr_emotion_distance < prev_emotion_distance and prev_emotion_distance > 0:
            reward += self.emotion_improvement_weight
        
        # Penalty for excessive skips
        if skip_count > 2:
            reward -= skip_count * self.skip_penalty_weight
        
        return reward


class QLearningAgent:
    """
    Tabular Q-Learning agent for adaptive teaching strategy selection.
    
    Maintains a Q-table: Q[state] -> {action: q_value}
    where state = (emotion, performance_level)
    """
    
    def __init__(self, 
                 learning_rate=0.1,
                 discount_factor=0.95,
                 epsilon=0.2,
                 epsilon_decay=0.995,
                 min_epsilon=0.01):
        """
        Initialize Q-Learning agent.
        
        Args:
            learning_rate (alpha): controls how much new experience overwrites old
            discount_factor (gamma): weight of future rewards vs immediate rewards
            epsilon: exploration probability (epsilon-greedy)
            epsilon_decay: decay rate for epsilon per episode
            min_epsilon: minimum epsilon value to maintain exploration
        """
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.min_epsilon = min_epsilon
        
        # Q-table: {state: {action: q_value}}
        self.q_table = defaultdict(lambda: {a: 0.0 for a in range(4)})
        
        # Reward tracker for analysis
        self.episode_rewards = []
        self.episode_count = 0
        self.update_count = 0
    
    def _make_state(self, emotion, performance_level):
        """Create a hashable state tuple."""
        return (emotion, performance_level)
    
    def select_action(self, emotion, performance_level, explore=True):
        """
        Select action using epsilon-greedy policy.
        
        Args:
            emotion: emotion label (string, e.g., "Engaged")
            performance_level: performance level (string, e.g., "Low")
            explore: if False, use greedy policy (no exploration)
        
        Returns:
            int: selected action (0-3)
        """
        state = self._make_state(emotion, performance_level)
        
        if explore and np.random.random() < self.epsilon:
            # Exploration: random action
            return np.random.randint(0, 4)
        else:
            # Exploitation: best known action
            q_values = self.q_table[state]
            max_q = max(q_values.values())
            # Handle ties by selecting randomly among max Q-values
            best_actions = [a for a, q in q_values.items() if q == max_q]
            return np.random.choice(best_actions)
    
    def update_q_value(self, 
                       emotion, 
                       performance_level,
                       action,
                       reward,
                       next_emotion,
                       next_performance_level,
                       done=False):
        """
        Update Q-value using Q-learning update rule.
        Q(s,a) <- Q(s,a) + alpha * [r + gamma * max_a' Q(s',a') - Q(s,a)]
        
        Args:
            emotion: current emotion
            performance_level: current performance level
            action: action taken
            reward: reward received
            next_emotion: next emotion
            next_performance_level: next performance level
            done: whether episode is done
        """
        state = self._make_state(emotion, performance_level)
        next_state = self._make_state(next_emotion, next_performance_level)
        
        # Get current Q-value
        current_q = self.q_table[state][action]
        
        # Get max Q-value for next state
        if done:
            max_next_q = 0  # Terminal state has no future reward
        else:
            max_next_q = max(self.q_table[next_state].values())
        
        # Calculate TD error and new Q-value
        td_error = reward + (self.discount_factor * max_next_q) - current_q
        new_q = current_q + (self.learning_rate * td_error)
        
        # Update Q-table
        self.q_table[state][action] = new_q
        self.update_count += 1
    
    def decay_epsilon(self):
        """Decay exploration rate after each episode."""
        self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)
        self.episode_count += 1
    
    def record_episode_reward(self, total_reward):
        """Record cumulative reward for an episode."""
        self.episode_rewards.append(total_reward)
    
    def get_q_table_summary(self):
        """
        Return human-readable Q-table summary.
        
        Returns:
            dict mapping states to action Q-values
        """
        summary = {}
        for state, actions in self.q_table.items():
            state_str = f"{state[0]}_{state[1]}"
            summary[state_str] = {
                ACTION_LABELS[a]: round(q, 4) 
                for a, q in actions.items()
            }
        return summary
    
    def save(self, filepath):
        """Save Q-table and parameters to JSON."""
        checkpoint = {
            'q_table': {
                f"{state[0]}_{state[1]}": {
                    str(a): float(q) 
                    for a, q in actions.items()
                }
                for state, actions in self.q_table.items()
            },
            'learning_rate': self.learning_rate,
            'discount_factor': self.discount_factor,
            'epsilon': self.epsilon,
            'epsilon_decay': self.epsilon_decay,
            'min_epsilon': self.min_epsilon,
            'episode_count': self.episode_count,
            'update_count': self.update_count,
            'episode_rewards': self.episode_rewards
        }
        
        with open(filepath, 'w') as f:
            json.dump(checkpoint, f, indent=2)
    
    @staticmethod
    def load(filepath):
        """Load Q-table and parameters from JSON."""
        with open(filepath, 'r') as f:
            checkpoint = json.load(f)
        
        agent = QLearningAgent(
            learning_rate=checkpoint['learning_rate'],
            discount_factor=checkpoint['discount_factor'],
            epsilon=checkpoint['epsilon'],
            epsilon_decay=checkpoint['epsilon_decay'],
            min_epsilon=checkpoint['min_epsilon']
        )
        
        # Rebuild Q-table
        for state_str, actions in checkpoint['q_table'].items():
            parts = state_str.split('_')
            state = (parts[0], parts[1])
            agent.q_table[state] = {
                int(a): float(q) 
                for a, q in actions.items()
            }
        
        agent.episode_count = checkpoint['episode_count']
        agent.update_count = checkpoint['update_count']
        agent.episode_rewards = checkpoint['episode_rewards']
        
        return agent
