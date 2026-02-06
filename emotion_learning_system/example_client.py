"""
Example Client for Emotion-Aware Adaptive Learning System API
Demonstrates how to interact with the FastAPI backend
"""

import requests
import json
from typing import Dict, Any


class LearningSystemClient:
    """Client for interacting with the Adaptive Learning System API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize API client.
        
        Args:
            base_url: base URL of the FastAPI server
        """
        self.base_url = base_url
    
    def predict(self, 
                accuracy: float,
                avg_time_per_question: float,
                skip_count: int,
                hint_count: int,
                attempt_count: int = 1) -> Dict[str, Any]:
        """
        Get emotion prediction and teaching action.
        
        Args:
            accuracy: accuracy score (0-1)
            avg_time_per_question: average time per question (seconds)
            skip_count: number of skipped questions
            hint_count: number of hints used
            attempt_count: number of attempts
        
        Returns:
            dict with emotion, action, and reasoning
        """
        data = {
            "accuracy": accuracy,
            "avg_time_per_question": avg_time_per_question,
            "skip_count": skip_count,
            "hint_count": hint_count,
            "attempt_count": attempt_count
        }
        
        response = requests.post(f"{self.base_url}/predict", json=data)
        return response.json()
    
    def update(self,
               prev_accuracy: float,
               prev_time: float,
               prev_skips: int,
               prev_hints: int,
               action_id: int,
               new_accuracy: float,
               new_time: float,
               new_skips: int,
               new_hints: int) -> Dict[str, Any]:
        """
        Update RL agent with feedback about action.
        
        Args:
            prev_*: interaction data before action
            action_id: ID of action that was taken (0-3)
            new_*: interaction data after action
        
        Returns:
            dict with reward and updated Q-table sample
        """
        prev_data = {
            "accuracy": prev_accuracy,
            "avg_time_per_question": prev_time,
            "skip_count": prev_skips,
            "hint_count": prev_hints,
            "attempt_count": 1
        }
        
        new_data = {
            "accuracy": new_accuracy,
            "avg_time_per_question": new_time,
            "skip_count": new_skips,
            "hint_count": new_hints,
            "attempt_count": 1
        }
        
        params = {
            "prev_data": prev_data,
            "action_id": action_id,
            "new_data": new_data,
            "skip_count": new_skips
        }
        
        response = requests.post(f"{self.base_url}/update", json=params)
        return response.json()
    
    def status(self) -> Dict[str, Any]:
        """Get system status and statistics."""
        response = requests.get(f"{self.base_url}/status")
        return response.json()
    
    def health_check(self) -> bool:
        """Check if server is healthy."""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2)
            return response.status_code == 200
        except:
            return False


def example_basic_prediction():
    """Example: Get emotion and teaching action."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Prediction")
    print("="*70)
    
    client = LearningSystemClient()
    
    # Check if server is running
    if not client.health_check():
        print("ERROR: Server is not running!")
        print("Start it with: python -m uvicorn src.api:app --reload")
        return
    
    print("\nStudent 1: Engaged Learner")
    print("-" * 70)
    result = client.predict(
        accuracy=0.85,
        avg_time_per_question=25,
        skip_count=0,
        hint_count=1,
        attempt_count=1
    )
    print(f"Emotion: {result['emotion']}")
    print(f"Probabilities: {json.dumps(result['emotion_probabilities'], indent=2)}")
    print(f"Recommended Action: {result['action']}")
    print(f"Performance Level: {result['performance_level']}")
    print(f"Reasoning: {result['reasoning']}")
    
    print("\nStudent 2: Confused Learner")
    print("-" * 70)
    result = client.predict(
        accuracy=0.45,
        avg_time_per_question=75,
        skip_count=1,
        hint_count=4,
        attempt_count=3
    )
    print(f"Emotion: {result['emotion']}")
    print(f"Probabilities: {json.dumps(result['emotion_probabilities'], indent=2)}")
    print(f"Recommended Action: {result['action']}")
    print(f"Performance Level: {result['performance_level']}")
    print(f"Reasoning: {result['reasoning']}")
    
    print("\nStudent 3: Frustrated Learner")
    print("-" * 70)
    result = client.predict(
        accuracy=0.30,
        avg_time_per_question=100,
        skip_count=5,
        hint_count=2,
        attempt_count=4
    )
    print(f"Emotion: {result['emotion']}")
    print(f"Recommended Action: {result['action']}")
    print(f"Reasoning: {result['reasoning']}")


def example_learning_cycle():
    """Example: Full learning cycle with feedback."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Complete Learning Cycle")
    print("="*70)
    
    client = LearningSystemClient()
    
    if not client.health_check():
        print("ERROR: Server is not running!")
        return
    
    print("\nPhase 1: Initial Assessment")
    print("-" * 70)
    
    prev_result = client.predict(
        accuracy=0.50,
        avg_time_per_question=60,
        skip_count=2,
        hint_count=2,
        attempt_count=2
    )
    
    print(f"Student Emotion: {prev_result['emotion']}")
    print(f"Performance Level: {prev_result['performance_level']}")
    print(f"Recommended Action: {prev_result['action']}")
    action_id = prev_result['action_id']
    
    print("\nPhase 2: Simulate Student Response to Action")
    print("-" * 70)
    print(f"Action taken: {prev_result['action']}")
    print("Student works for 5 minutes...")
    print("Student accuracy improved!")
    
    print("\nPhase 3: Update System with Feedback")
    print("-" * 70)
    
    update_result = client.update(
        prev_accuracy=0.50,
        prev_time=60,
        prev_skips=2,
        prev_hints=2,
        action_id=action_id,
        new_accuracy=0.65,  # Improved!
        new_time=45,        # Better focus
        new_skips=1,        # Fewer skips
        new_hints=3         # Asked for help
    )
    
    print(f"Reward for this action: {update_result['reward']:.3f}")
    print(f"Q-table sample after update:")
    for state, actions in list(update_result['q_table_sample'].items())[:2]:
        print(f"  State: {state}")
        for action, q_val in actions.items():
            print(f"    {action}: {q_val:.4f}")
    
    print("\nPhase 4: New Prediction with Updated Policy")
    print("-" * 70)
    
    new_result = client.predict(
        accuracy=0.65,
        avg_time_per_question=45,
        skip_count=1,
        hint_count=3,
        attempt_count=3
    )
    
    print(f"Updated Emotion: {new_result['emotion']}")
    print(f"New Recommended Action: {new_result['action']}")
    print(f"New Reasoning: {new_result['reasoning']}")


def example_system_monitoring():
    """Example: Monitor system status and learning progress."""
    print("\n" + "="*70)
    print("EXAMPLE 3: System Monitoring")
    print("="*70)
    
    client = LearningSystemClient()
    
    if not client.health_check():
        print("ERROR: Server is not running!")
        return
    
    status = client.status()
    
    print(f"\nSystem Status: {status['status']}")
    print(f"\nEmotion Classifier:")
    print(f"  Status: {status['emotion_classifier']['status']}")
    print(f"  Model Type: {status['emotion_classifier']['model_type']}")
    
    print(f"\nRL Agent Learning Progress:")
    print(f"  Episodes Completed: {status['rl_agent']['episodes_completed']}")
    print(f"  Q-Value Updates: {status['rl_agent']['updates_performed']}")
    print(f"  Current Exploration Rate (epsilon): {status['rl_agent']['current_epsilon']}")
    print(f"  Average Episode Reward: {status['rl_agent']['avg_episode_reward']}")
    print(f"  Unique States Explored: {status['q_table_states']}")


def example_batch_predictions():
    """Example: Make predictions for multiple students."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Batch Predictions for Multiple Students")
    print("="*70)
    
    client = LearningSystemClient()
    
    if not client.health_check():
        print("ERROR: Server is not running!")
        return
    
    students = [
        {
            "name": "Alice (Highly Engaged)",
            "accuracy": 0.90,
            "avg_time_per_question": 20,
            "skip_count": 0,
            "hint_count": 0,
            "attempt_count": 1
        },
        {
            "name": "Bob (Learning)",
            "accuracy": 0.60,
            "avg_time_per_question": 50,
            "skip_count": 1,
            "hint_count": 2,
            "attempt_count": 2
        },
        {
            "name": "Charlie (Struggling)",
            "accuracy": 0.25,
            "avg_time_per_question": 120,
            "skip_count": 8,
            "hint_count": 1,
            "attempt_count": 4
        },
        {
            "name": "Diana (Bored)",
            "accuracy": 0.92,
            "avg_time_per_question": 5,
            "skip_count": 7,
            "hint_count": 0,
            "attempt_count": 1
        }
    ]
    
    print("\nAnalyzing 4 students...")
    print("-" * 70)
    
    for student in students:
        name = student.pop("name")
        result = client.predict(**student)
        
        print(f"\n{name}")
        print(f"  Emotion: {result['emotion']}")
        print(f"  Action: {result['action']}")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("EMOTION-AWARE ADAPTIVE LEARNING SYSTEM - CLIENT EXAMPLES")
    print("="*70)
    print("\nNOTE: Make sure the API server is running!")
    print("Start it with: python -m uvicorn src.api:app --reload")
    
    try:
        example_basic_prediction()
        example_learning_cycle()
        example_system_monitoring()
        example_batch_predictions()
        
        print("\n" + "="*70)
        print("All examples completed successfully!")
        print("="*70 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to API server.")
        print("Make sure it's running: python -m uvicorn src.api:app --reload")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
