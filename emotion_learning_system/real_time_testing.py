"""
Real-Time Testing Guide for Emotion-Aware Adaptive Learning System
Test the model with actual student interaction data from your Node.js backend
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any


class RealTimeTestingClient:
    """
    Client for testing the adaptive learning system with real student data.
    Connects to the API server and processes live student interactions.
    """
    
    def __init__(self, api_url: str = "http://localhost:8000", verbose: bool = True):
        """
        Initialize real-time testing client.
        
        Args:
            api_url: URL of the FastAPI server
            verbose: print detailed logs
        """
        self.api_url = api_url
        self.verbose = verbose
        self.session_history = []
        self.predictions_log = []
        self.feedback_log = []
    
    def check_api_health(self) -> bool:
        """Check if API server is running."""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=2)
            if self.verbose:
                print("✓ API Server is running")
            return response.status_code == 200
        except:
            print("✗ ERROR: API server is not running!")
            print("  Start it with: python -m uvicorn src.api:app --reload")
            return False
    
    def process_student_interaction(self, 
                                   student_id: str,
                                   accuracy: float,
                                   avg_time_per_question: float,
                                   skip_count: int,
                                   hint_count: int,
                                   attempt_count: int = 1) -> Dict[str, Any]:
        """
        Process a single student interaction and get prediction.
        
        Args:
            student_id: unique student identifier
            accuracy: accuracy score (0-1)
            avg_time_per_question: average time per question (seconds)
            skip_count: number of skipped questions
            hint_count: number of hints used
            attempt_count: number of attempts
        
        Returns:
            dict with emotion, action, and metadata
        """
        # Validate input
        if accuracy < 0 or accuracy > 1:
            print(f"  ⚠ Warning: accuracy {accuracy} out of range [0,1], clipping...")
            accuracy = max(0, min(1, accuracy))
        
        interaction = {
            "accuracy": accuracy,
            "avg_time_per_question": avg_time_per_question,
            "skip_count": skip_count,
            "hint_count": hint_count,
            "attempt_count": attempt_count
        }
        
        try:
            # Call API
            response = requests.post(
                f"{self.api_url}/predict",
                json=interaction,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Log the prediction
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'student_id': student_id,
                    'input': interaction,
                    'output': result
                }
                self.predictions_log.append(log_entry)
                
                if self.verbose:
                    self._print_prediction(student_id, interaction, result)
                
                return result
            else:
                print(f"  ✗ API Error: {response.status_code}")
                print(f"    {response.text}")
                return None
        
        except requests.exceptions.Timeout:
            print("  ✗ API request timeout")
            return None
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return None
    
    def provide_feedback(self,
                        student_id: str,
                        prev_interaction: Dict,
                        action_taken: int,
                        new_interaction: Dict,
                        skip_count: int = 0) -> Dict[str, Any]:
        """
        Provide feedback about action outcome.
        Updates RL agent based on student response.
        
        Args:
            student_id: student identifier
            prev_interaction: interaction data before action
            action_taken: action ID that was recommended
            new_interaction: interaction data after student response
            skip_count: number of skips in this session
        
        Returns:
            dict with reward and updated Q-table sample
        """
        try:
            response = requests.post(
                f"{self.api_url}/update",
                json={
                    "prev_data": prev_interaction,
                    "action_id": action_taken,
                    "new_data": new_interaction,
                    "skip_count": skip_count
                },
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Log the feedback
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'student_id': student_id,
                    'action_id': action_taken,
                    'reward': result['reward']
                }
                self.feedback_log.append(log_entry)
                
                if self.verbose:
                    self._print_feedback(student_id, result)
                
                return result
            else:
                print(f"  ✗ API Error: {response.status_code}")
                return None
        
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return None
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status and learning metrics."""
        try:
            response = requests.get(f"{self.api_url}/status", timeout=5)
            return response.json()
        except Exception as e:
            print(f"Error getting status: {e}")
            return None
    
    def _print_prediction(self, student_id, interaction, result):
        """Pretty print prediction result."""
        print(f"\n{'─'*70}")
        print(f"Student: {student_id}")
        print(f"Timestamp: {datetime.now().strftime('%H:%M:%S')}")
        print(f"\nInput:")
        print(f"  Accuracy: {interaction['accuracy']:.1%}")
        print(f"  Time/Q: {interaction['avg_time_per_question']:.1f}s")
        print(f"  Skips: {interaction['skip_count']} | Hints: {interaction['hint_count']}")
        print(f"\nOutput:")
        print(f"  Emotion: {result['emotion']} (confidence: {max(result['emotion_probabilities'].values()):.1%})")
        print(f"  Performance: {result['performance_level']}")
        print(f"  Action: {result['action']}")
        print(f"  Reasoning: {result['reasoning']}")
        print(f"{'─'*70}")
    
    def _print_feedback(self, student_id, result):
        """Pretty print feedback result."""
        print(f"\n  ✓ Feedback Processed")
        print(f"    Reward: {result['reward']:.3f}")
        print(f"    Q-Table Updated")
    
    def print_session_summary(self):
        """Print summary of testing session."""
        print("\n" + "="*70)
        print("SESSION SUMMARY")
        print("="*70)
        print(f"Total Predictions: {len(self.predictions_log)}")
        print(f"Total Feedback Updates: {len(self.feedback_log)}")
        
        if self.feedback_log:
            rewards = [f['reward'] for f in self.feedback_log]
            print(f"Average Reward: {sum(rewards)/len(rewards):.3f}")
            print(f"Max Reward: {max(rewards):.3f}")
            print(f"Min Reward: {min(rewards):.3f}")
        
        status = self.get_system_status()
        if status:
            print(f"\nRL Agent Progress:")
            print(f"  Total Episodes: {status['rl_agent']['episodes_completed']}")
            print(f"  Total Updates: {status['rl_agent']['updates_performed']}")
            print(f"  Unique States: {status['q_table_states']}")
            print(f"  Current Epsilon: {status['rl_agent']['current_epsilon']}")
        
        print("="*70 + "\n")
    
    def export_logs(self, filename: str = "testing_logs.json"):
        """Export testing logs to JSON file."""
        logs = {
            'timestamp': datetime.now().isoformat(),
            'total_predictions': len(self.predictions_log),
            'total_feedback': len(self.feedback_log),
            'predictions': self.predictions_log,
            'feedback': self.feedback_log
        }
        
        with open(filename, 'w') as f:
            json.dump(logs, f, indent=2)
        
        print(f"✓ Logs exported to {filename}")


# ============================================================================
# EXAMPLE 1: Test Single Student Interaction
# ============================================================================

def example_1_single_interaction():
    """Test a single student interaction."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Single Student Interaction")
    print("="*70)
    
    client = RealTimeTestingClient(verbose=True)
    
    if not client.check_api_health():
        return
    
    # Test a real student scenario
    result = client.process_student_interaction(
        student_id="STUDENT_001",
        accuracy=0.65,
        avg_time_per_question=42.5,
        skip_count=1,
        hint_count=2,
        attempt_count=2
    )
    
    if result:
        print("\n✓ Prediction successful")


# ============================================================================
# EXAMPLE 2: Simulate Real-Time Student Session
# ============================================================================

def example_2_real_time_session():
    """Simulate a real-time student learning session."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Real-Time Student Session (10 minutes)")
    print("="*70)
    
    client = RealTimeTestingClient(verbose=True)
    
    if not client.check_api_health():
        return
    
    student_id = "STUDENT_002"
    
    # Simulate a student learning session with improving performance
    interactions = [
        # Beginning (confused)
        {
            'accuracy': 0.40,
            'avg_time_per_question': 90,
            'skip_count': 3,
            'hint_count': 1,
            'attempt_count': 2
        },
        # After first hint
        {
            'accuracy': 0.50,
            'avg_time_per_question': 70,
            'skip_count': 2,
            'hint_count': 3,
            'attempt_count': 3
        },
        # After encouragement
        {
            'accuracy': 0.60,
            'avg_time_per_question': 55,
            'skip_count': 1,
            'hint_count': 2,
            'attempt_count': 2
        },
        # Final (improved)
        {
            'accuracy': 0.75,
            'avg_time_per_question': 40,
            'skip_count': 0,
            'hint_count': 1,
            'attempt_count': 1
        }
    ]
    
    prev_interaction = None
    prev_action = None
    
    for i, interaction in enumerate(interactions):
        print(f"\n[STEP {i+1}] Student interaction at {datetime.now().strftime('%H:%M:%S')}")
        
        # Get prediction
        result = client.process_student_interaction(student_id, **interaction)
        
        if result and prev_interaction is not None:
            # Provide feedback about previous action
            print(f"\n[FEEDBACK] Updating system about previous action...")
            feedback = client.provide_feedback(
                student_id=student_id,
                prev_interaction=prev_interaction,
                action_taken=prev_action,
                new_interaction=interaction,
                skip_count=interaction['skip_count']
            )
        
        if result:
            prev_interaction = interaction
            prev_action = result['action_id']
        
        # Simulate time between interactions (2 seconds for demo)
        if i < len(interactions) - 1:
            print("\n  [Waiting 2 seconds for next interaction...]")
            time.sleep(2)
    
    client.print_session_summary()


# ============================================================================
# EXAMPLE 3: Multiple Students in Parallel
# ============================================================================

def example_3_multiple_students():
    """Test multiple students simultaneously."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Multiple Students Testing")
    print("="*70)
    
    client = RealTimeTestingClient(verbose=False)
    
    if not client.check_api_health():
        return
    
    # Different student profiles
    students = [
        {
            'id': 'STUDENT_A',
            'accuracy': 0.85,
            'time': 25,
            'skips': 0,
            'hints': 1,
            'label': 'High Performer'
        },
        {
            'id': 'STUDENT_B',
            'accuracy': 0.55,
            'time': 65,
            'skips': 2,
            'hints': 3,
            'label': 'Average Learner'
        },
        {
            'id': 'STUDENT_C',
            'accuracy': 0.25,
            'time': 120,
            'skips': 6,
            'hints': 1,
            'label': 'Struggling Student'
        },
        {
            'id': 'STUDENT_D',
            'accuracy': 0.90,
            'time': 8,
            'skips': 5,
            'hints': 0,
            'label': 'Bored Student'
        }
    ]
    
    print("\nProcessing 4 students in sequence...\n")
    
    for student in students:
        result = client.process_student_interaction(
            student_id=student['id'],
            accuracy=student['accuracy'],
            avg_time_per_question=student['time'],
            skip_count=student['skips'],
            hint_count=student['hints']
        )
        
        if result:
            print(f"  {student['label']}: {result['emotion']} → {result['action']}")
    
    client.print_session_summary()


# ============================================================================
# EXAMPLE 4: Batch Testing from CSV
# ============================================================================

def example_4_batch_from_csv():
    """Test with data from a CSV file (e.g., from learning platform logs)."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Batch Testing from CSV File")
    print("="*70)
    
    client = RealTimeTestingClient(verbose=False)
    
    if not client.check_api_health():
        return
    
    # Example: Load from your CSV file
    # Replace 'student_logs.csv' with your actual data file
    
    try:
        import pandas as pd
        df = pd.read_csv('student_logs.csv')
        
        print(f"\nLoaded {len(df)} student interactions from CSV")
        print(f"Columns: {list(df.columns)}\n")
        
        # Process each row
        for idx, row in df.iterrows():
            result = client.process_student_interaction(
                student_id=row['student_id'],
                accuracy=row['accuracy'],
                avg_time_per_question=row['avg_time_per_question'],
                skip_count=row['skip_count'],
                hint_count=row['hint_count'],
                attempt_count=row.get('attempt_count', 1)
            )
            
            if (idx + 1) % 10 == 0:
                print(f"  Processed {idx+1}/{len(df)} records...")
        
        print(f"\n✓ Batch processing complete")
        client.print_session_summary()
        client.export_logs(f"batch_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    
    except FileNotFoundError:
        print("  ℹ CSV file not found (student_logs.csv)")
        print("  To use this example:")
        print("    1. Create a CSV file with columns: student_id, accuracy, avg_time_per_question, skip_count, hint_count")
        print("    2. Save it as 'student_logs.csv'")
        print("    3. Run this example again")


# ============================================================================
# EXAMPLE 5: Compare Model Predictions with Ground Truth
# ============================================================================

def example_5_prediction_validation():
    """Validate predictions by comparing with manual annotations."""
    print("\n" + "="*70)
    print("EXAMPLE 5: Prediction Validation")
    print("="*70)
    
    client = RealTimeTestingClient(verbose=False)
    
    if not client.check_api_health():
        return
    
    # Test cases with known ground truth
    test_cases = [
        {
            'data': {'accuracy': 0.85, 'avg_time_per_question': 25, 'skip_count': 0, 'hint_count': 1, 'attempt_count': 1},
            'expected_emotion': 'Engaged',
            'label': 'Engaged Learner'
        },
        {
            'data': {'accuracy': 0.45, 'avg_time_per_question': 75, 'skip_count': 1, 'hint_count': 4, 'attempt_count': 3},
            'expected_emotion': 'Confused',
            'label': 'Confused Learner'
        },
        {
            'data': {'accuracy': 0.30, 'avg_time_per_question': 100, 'skip_count': 5, 'hint_count': 2, 'attempt_count': 4},
            'expected_emotion': 'Frustrated',
            'label': 'Frustrated Learner'
        },
        {
            'data': {'accuracy': 0.88, 'avg_time_per_question': 8, 'skip_count': 6, 'hint_count': 0, 'attempt_count': 1},
            'expected_emotion': 'Bored',
            'label': 'Bored Learner'
        }
    ]
    
    correct = 0
    total = len(test_cases)
    
    print(f"\nValidating predictions on {total} test cases...\n")
    
    for test in test_cases:
        result = client.process_student_interaction(
            student_id=test['label'],
            **test['data']
        )
        
        if result:
            predicted = result['emotion']
            expected = test['expected_emotion']
            match = "✓" if predicted == expected else "✗"
            
            print(f"{match} {test['label']}")
            print(f"    Expected: {expected}, Got: {predicted}")
            
            if predicted == expected:
                correct += 1
    
    accuracy = (correct / total) * 100
    print(f"\nValidation Accuracy: {correct}/{total} ({accuracy:.1f}%)")


# ============================================================================
# EXAMPLE 6: Monitor RL Learning Progress
# ============================================================================

def example_6_rl_monitoring():
    """Monitor RL agent learning progress over time."""
    print("\n" + "="*70)
    print("EXAMPLE 6: RL Agent Learning Progress Monitoring")
    print("="*70)
    
    client = RealTimeTestingClient(verbose=False)
    
    if not client.check_api_health():
        return
    
    print("\nMonitoring RL agent for 1 minute...\n")
    print(f"{'Time':<12} {'Episodes':<12} {'Updates':<12} {'Epsilon':<12} {'States':<10}")
    print("─" * 60)
    
    start_time = time.time()
    interval = 10  # seconds
    
    while time.time() - start_time < 60:
        status = client.get_system_status()
        
        if status and 'rl_agent' in status:
            elapsed = int(time.time() - start_time)
            rl = status['rl_agent']
            
            print(f"{elapsed:<12}s {rl['episodes_completed']:<12} "
                  f"{rl['updates_performed']:<12} {rl['current_epsilon']:<12} "
                  f"{status['q_table_states']:<10}")
        
        time.sleep(interval)
    
    print("\n✓ Monitoring complete")


# ============================================================================
# MAIN TESTING ORCHESTRATOR
# ============================================================================

def main():
    """Run real-time testing examples."""
    print("\n" + "="*80)
    print("REAL-TIME TESTING GUIDE - Emotion-Aware Adaptive Learning System")
    print("="*80)
    print("\nBefore running examples:")
    print("  1. Start API server: python -m uvicorn src.api:app --reload")
    print("  2. Wait for 'Uvicorn running on http://0.0.0.0:8000'")
    print()
    
    examples = [
        ("1", "Single Student Interaction", example_1_single_interaction),
        ("2", "Real-Time Student Session", example_2_real_time_session),
        ("3", "Multiple Students Testing", example_3_multiple_students),
        ("4", "Batch Testing from CSV", example_4_batch_from_csv),
        ("5", "Prediction Validation", example_5_prediction_validation),
        ("6", "RL Learning Monitoring", example_6_rl_monitoring),
    ]
    
    print("Available Examples:")
    for num, name, _ in examples:
        print(f"  {num}. {name}")
    
    print("\nRunning all examples...\n")
    
    for num, name, func in examples:
        try:
            func()
        except Exception as e:
            print(f"\n✗ Error in Example {num}: {e}")
            import traceback
            traceback.print_exc()
        
        print()


if __name__ == "__main__":
    main()
