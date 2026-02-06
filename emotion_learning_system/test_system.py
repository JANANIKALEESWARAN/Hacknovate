"""
System Integration Tests
Tests emotion classifier, RL agent, and full system pipeline
"""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

from src.emotion_classifier import EmotionClassifier, EMOTION_LABELS
from src.rl_agent import QLearningAgent, ACTION_LABELS
from src.learning_system import AdaptiveLearningSystem
from src.data_generator import generate_synthetic_data, generate_interaction_samples


def test_emotion_classifier():
    """Test emotion classifier basic functionality."""
    print("\n[TEST 1] Emotion Classifier")
    print("-" * 60)
    
    # Generate test data
    X, y = generate_synthetic_data(n_samples_per_emotion=30)
    
    # Train classifier (disable text features to match 5-feature training data)
    classifier = EmotionClassifier(use_text_features=False)
    classifier.train(X, y)
    
    assert classifier.is_fitted, "Classifier should be fitted"
    print("  ✓ Model training successful")
    
    # Test single prediction
    test_sample = {
        'accuracy': 0.85,
        'avg_time_per_question': 30,
        'skip_count': 0,
        'hint_count': 1,
        'attempt_count': 1
    }
    
    emotion = classifier.predict(test_sample)
    assert isinstance(emotion, str), "Prediction should be string"
    assert emotion in EMOTION_LABELS.values(), f"Invalid emotion: {emotion}"
    print(f"  ✓ Single prediction: {emotion}")
    
    # Test probability prediction
    emotion, proba = classifier.predict(test_sample, return_proba=True)
    assert isinstance(proba, dict), "Probabilities should be dict"
    assert len(proba) == 4, "Should have 4 emotion probabilities"
    assert abs(sum(proba.values()) - 1.0) < 0.01, "Probabilities should sum to 1"
    print(f"  ✓ Probability prediction: {emotion} ({max(proba.values()):.1%} confidence)")
    
    # Test batch prediction
    samples = [test_sample for _ in range(5)]
    emotions = classifier.predict_batch(samples)
    assert len(emotions) == 5, "Should predict 5 emotions"
    assert all(e in EMOTION_LABELS.values() for e in emotions), "All predictions should be valid"
    print(f"  ✓ Batch prediction: {len(emotions)} samples")
    
    # Test feature importance
    importance = classifier.get_feature_importance()
    assert len(importance) == 5, "Should have 5 features"
    assert all(v >= 0 for v in importance.values()), "Importances should be non-negative"
    print(f"  ✓ Feature importance: {max(importance.values()):.4f} max score")
    
    print("  ✓ All classifier tests passed!")


def test_rl_agent():
    """Test Q-learning RL agent."""
    print("\n[TEST 2] RL Agent (Q-Learning)")
    print("-" * 60)
    
    # Create agent
    agent = QLearningAgent(learning_rate=0.1, epsilon=0.3)
    print("  ✓ Agent initialized")
    
    # Test action selection
    action = agent.select_action("Engaged", "High", explore=False)
    assert 0 <= action <= 3, f"Invalid action: {action}"
    assert isinstance(action, (int, np.integer)), "Action should be integer"
    print(f"  ✓ Action selection: {action} ({ACTION_LABELS[action]})")
    
    # Test Q-value update
    agent.update_q_value(
        emotion="Engaged",
        performance_level="High",
        action=0,
        reward=1.0,
        next_emotion="Engaged",
        next_performance_level="High"
    )
    print("  ✓ Q-value update successful")
    
    # Test multiple updates
    for _ in range(10):
        agent.update_q_value(
            emotion="Confused",
            performance_level="Low",
            action=1,
            reward=0.5,
            next_emotion="Engaged",
            next_performance_level="Medium"
        )
    
    q_val = agent.q_table[("Confused", "Low")][1]
    assert q_val != 0.0, "Q-value should be updated from 0"
    print(f"  ✓ Convergence test: Q-value = {q_val:.4f}")
    
    # Test epsilon decay
    initial_eps = agent.epsilon
    for _ in range(50):
        agent.decay_epsilon()
    
    assert agent.epsilon < initial_eps, "Epsilon should decay"
    assert agent.epsilon >= agent.min_epsilon, "Epsilon should respect minimum"
    print(f"  ✓ Epsilon decay: {initial_eps:.4f} -> {agent.epsilon:.4f}")
    
    # Test Q-table summary
    agent.record_episode_reward(1.5)
    summary = agent.get_q_table_summary()
    assert isinstance(summary, dict), "Summary should be dict"
    print(f"  ✓ Q-table summary: {len(summary)} states tracked")
    
    print("  ✓ All RL agent tests passed!")


def test_learning_system():
    """Test integrated learning system."""
    print("\n[TEST 3] Integrated Learning System")
    print("-" * 60)
    
    # Generate training data
    X, y = generate_synthetic_data(n_samples_per_emotion=50)
    
    # Create and train classifier
    classifier = EmotionClassifier()
    classifier.train(X, y)
    
    # Create system
    system = AdaptiveLearningSystem(classifier)
    print("  ✓ System initialized")
    
    # Test prediction and action
    result = system.predict_and_act(generate_interaction_samples()[0])
    
    assert 'emotion' in result, "Result should have emotion"
    assert 'action' in result, "Result should have action"
    assert 'reasoning' in result, "Result should have reasoning"
    assert result['emotion'] in EMOTION_LABELS.values()
    assert result['action'] in ACTION_LABELS.values()
    print(f"  ✓ Prediction: {result['emotion']} -> {result['action']}")
    
    # Test feedback and update
    prev_data = generate_interaction_samples()[0]
    new_data = generate_interaction_samples()[1]
    
    reward = system.update_from_feedback(
        prev_data, 
        action_taken=1,
        new_data=new_data,
        skip_count=1
    )
    
    assert isinstance(reward, (int, float)), "Reward should be numeric"
    print(f"  ✓ RL update: reward={reward:.3f}")
    
    # Test performance level determination
    perf_low = system._determine_performance_level(0.3)
    perf_med = system._determine_performance_level(0.6)
    perf_high = system._determine_performance_level(0.8)
    
    assert perf_low == "Low"
    assert perf_med == "Medium"
    assert perf_high == "High"
    print(f"  ✓ Performance level classification correct")
    
    print("  ✓ All system integration tests passed!")


def test_data_generation():
    """Test synthetic data generation."""
    print("\n[TEST 4] Data Generation")
    print("-" * 60)
    
    # Generate data
    X, y = generate_synthetic_data(n_samples_per_emotion=50)
    
    assert X.shape[0] == 200, "Should have 200 samples (50*4)"
    assert X.shape[1] == 5, "Should have 5 features"
    assert len(y) == 200
    assert set(y) == {0, 1, 2, 3}, "Should have all 4 emotions"
    print(f"  ✓ Generated {X.shape[0]} samples with {X.shape[1]} features")
    
    # Check feature ranges
    assert 0 <= X[:, 0].min() and X[:, 0].max() <= 1, "Accuracy out of range"
    assert X[:, 1].min() >= 5, "Time should be >= 5 seconds"
    print(f"  ✓ Feature ranges valid")
    
    # Check class distribution
    unique, counts = np.unique(y, return_counts=True)
    assert len(unique) == 4, "Should have 4 unique classes"
    assert all(c == 50 for c in counts), "Should have balanced classes"
    print(f"  ✓ Balanced dataset: {dict(zip(unique, counts))}")
    
    # Test sample interactions
    samples = generate_interaction_samples()
    assert len(samples) == 5, "Should have 5 sample interactions"
    for sample in samples:
        assert all(k in sample for k in ['accuracy', 'avg_time_per_question', 
                                        'skip_count', 'hint_count', 'attempt_count'])
    print(f"  ✓ Generated {len(samples)} sample interactions")
    
    print("  ✓ All data generation tests passed!")


def test_input_validation():
    """Test error handling and fail-safe behavior."""
    print("\n[TEST 5] Input Validation & Error Handling")
    print("-" * 60)
    
    classifier = EmotionClassifier()
    X, y = generate_synthetic_data(n_samples_per_emotion=30)
    classifier.train(X, y)
    
    # Test out-of-range accuracy (should be clipped)
    sample = {
        'accuracy': 1.5,  # Out of range
        'avg_time_per_question': 30,
        'skip_count': 0,
        'hint_count': 0,
        'attempt_count': 1
    }
    emotion = classifier.predict(sample)
    assert emotion in EMOTION_LABELS.values()
    print("  ✓ Out-of-range accuracy handled (clipped to [0,1])")
    
    # Test missing optional field
    sample = {
        'accuracy': 0.5,
        'avg_time_per_question': 30,
        'skip_count': 0,
        'hint_count': 0
        # attempt_count omitted - should default to 1
    }
    emotion = classifier.predict(sample)
    assert emotion in EMOTION_LABELS.values()
    print("  ✓ Missing optional field handled (default value applied)")
    
    # Test negative skip count (should be corrected)
    sample = {
        'accuracy': 0.5,
        'avg_time_per_question': 30,
        'skip_count': -5,  # Invalid
        'hint_count': 0,
        'attempt_count': 1
    }
    emotion = classifier.predict(sample)
    assert emotion in EMOTION_LABELS.values()
    print("  ✓ Negative count handled (set to 0)")
    
    print("  ✓ All validation tests passed!")


def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("EMOTION-AWARE ADAPTIVE LEARNING SYSTEM - TEST SUITE")
    print("="*70)
    
    try:
        test_data_generation()
        test_emotion_classifier()
        test_rl_agent()
        test_learning_system()
        test_input_validation()
        
        print("\n" + "="*70)
        print("ALL TESTS PASSED! ✓")
        print("="*70)
        print("\nSystem is ready for training and deployment.")
        print()
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
