"""
Training Pipeline
Trains emotion classifier and RL agent on synthetic data
"""

import sys
from pathlib import Path
import numpy as np
import json

from src.emotion_classifier import EmotionClassifier
from src.rl_agent import QLearningAgent, RewardFunction, EMOTION_TO_ID
from src.data_generator import generate_synthetic_data, save_training_data
from src.evaluator import create_evaluation_report
from src.learning_system import AdaptiveLearningSystem


def train_emotion_classifier(X_train, y_train, model_type='randomforest'):
    """
    Train emotion classification model.
    
    Args:
        X_train: feature array
        y_train: labels
        model_type: 'randomforest' or 'logistic_regression'
    
    Returns:
        trained EmotionClassifier
    """
    print(f"\n[TRAINING] Emotion Classifier ({model_type})...")
    print(f"  Training samples: {len(X_train)}")
    print(f"  Features per sample: {X_train.shape[1]}")
    print(f"  Classes: 4 (Engaged, Confused, Frustrated, Bored)")
    
    # Disable text features for training with core behavioral data only
    classifier = EmotionClassifier(model_type=model_type, use_text_features=False)
    classifier.train(X_train, y_train)
    
    print(f"  ✓ Classifier trained successfully")
    
    # Show feature importance
    importance = classifier.get_feature_importance()
    print(f"\n  Feature Importance:")
    for feat, score in sorted(importance.items(), key=lambda x: x[1], reverse=True):
        print(f"    - {feat}: {score:.4f}")
    
    return classifier


def train_rl_agent(classifier, n_episodes=100, learning_rate=0.1):
    """
    Train RL agent through simulated learning sessions.
    
    Args:
        classifier: trained EmotionClassifier
        n_episodes: number of training episodes
        learning_rate: Q-learning alpha parameter
    
    Returns:
        trained QLearningAgent
    """
    print(f"\n[TRAINING] RL Agent (Q-Learning)...")
    print(f"  Episodes: {n_episodes}")
    print(f"  Learning rate: {learning_rate}")
    
    # Create agent and reward function
    agent = QLearningAgent(learning_rate=learning_rate)
    reward_func = RewardFunction()
    
    # Simulate training episodes
    for episode in range(n_episodes):
        # Generate random initial state
        accuracy = np.random.uniform(0.3, 0.9)
        skip_count = np.random.randint(0, 5)
        
        prev_data = {
            'accuracy': accuracy,
            'avg_time_per_question': np.random.uniform(20, 100),
            'skip_count': skip_count,
            'hint_count': np.random.randint(0, 5),
            'attempt_count': np.random.randint(1, 4)
        }
        
        # Get current emotion and performance
        emotion = classifier.predict(prev_data)
        performance = "Low" if accuracy < 0.5 else ("Medium" if accuracy < 0.75 else "High")
        
        # Agent selects action
        action = agent.select_action(emotion, performance, explore=True)
        
        # Simulate student response to action
        accuracy_change = np.random.uniform(-0.15, 0.15)
        new_accuracy = np.clip(accuracy + accuracy_change, 0, 1)
        
        new_data = {
            'accuracy': new_accuracy,
            'avg_time_per_question': prev_data['avg_time_per_question'] + np.random.uniform(-10, 10),
            'skip_count': max(0, skip_count + np.random.randint(-1, 2)),
            'hint_count': prev_data['hint_count'] + np.random.randint(-1, 2),
            'attempt_count': prev_data['attempt_count']
        }
        
        # Get new emotion
        new_emotion = classifier.predict(new_data)
        new_performance = "Low" if new_accuracy < 0.5 else ("Medium" if new_accuracy < 0.75 else "High")
        
        # Calculate reward
        reward = reward_func.calculate_reward(
            accuracy, new_accuracy,
            emotion, new_emotion,
            skip_count,
            EMOTION_TO_ID
        )
        
        # Update Q-value
        agent.update_q_value(
            emotion, performance,
            action,
            reward,
            new_emotion, new_performance
        )
        
        # Record episode reward
        agent.record_episode_reward(reward)
        
        # Decay epsilon
        agent.decay_epsilon()
        
        if (episode + 1) % max(1, n_episodes // 10) == 0:
            avg_reward = np.mean(agent.episode_rewards[-max(1, n_episodes//10):])
            print(f"  Episode {episode+1}/{n_episodes}: "
                  f"avg_reward={avg_reward:.3f}, epsilon={agent.epsilon:.4f}")
    
    print(f"  ✓ RL Agent trained successfully")
    print(f"  Total updates: {agent.update_count}")
    print(f"  Unique states: {len(agent.q_table)}")
    
    return agent


def main():
    """Main training pipeline."""
    print("\n" + "="*70)
    print("EMOTION-AWARE ADAPTIVE LEARNING SYSTEM - TRAINING PIPELINE")
    print("="*70)
    
    # Create output directories
    Path('models').mkdir(exist_ok=True)
    Path('data').mkdir(exist_ok=True)
    Path('visualizations').mkdir(exist_ok=True)
    
    # Step 1: Generate synthetic data
    print("\n[STEP 1] Generating Synthetic Training Data...")
    X_train, y_train = generate_synthetic_data(n_samples_per_emotion=150)
    X_test, y_test = generate_synthetic_data(n_samples_per_emotion=50)
    
    print(f"  Training set: {X_train.shape[0]} samples")
    print(f"  Test set: {X_test.shape[0]} samples")
    print(f"  Features: {X_train.shape[1]}")
    
    # Save training data
    save_training_data(X_train, y_train, 'data/training_data.csv')
    
    # Step 2: Train emotion classifier
    print("\n[STEP 2] Training Emotion Classification Model...")
    classifier = train_emotion_classifier(X_train, y_train, model_type='randomforest')
    
    # Save classifier
    classifier.save('models/emotion_classifier.pkl')
    print(f"  ✓ Classifier saved to models/emotion_classifier.pkl")
    
    # Step 3: Train RL agent
    print("\n[STEP 3] Training Reinforcement Learning Agent...")
    agent = train_rl_agent(classifier, n_episodes=200, learning_rate=0.15)
    
    # Save agent
    agent.save('models/rl_agent.json')
    print(f"  ✓ RL Agent saved to models/rl_agent.json")
    
    # Step 4: Evaluation
    print("\n[STEP 4] Evaluating System Performance...")
    report = create_evaluation_report(classifier, agent, X_test, y_test)
    
    # Save report
    with open('models/evaluation_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    print(f"  ✓ Evaluation report saved to models/evaluation_report.json")
    
    # Step 5: Demo predictions
    print("\n[STEP 5] Demo Predictions")
    print("-" * 70)
    
    system = AdaptiveLearningSystem(classifier, agent)
    
    demo_samples = [
        {
            'accuracy': 0.85,
            'avg_time_per_question': 25,
            'skip_count': 0,
            'hint_count': 1,
            'attempt_count': 1,
            'label': 'Engaged Student'
        },
        {
            'accuracy': 0.45,
            'avg_time_per_question': 75,
            'skip_count': 1,
            'hint_count': 4,
            'attempt_count': 3,
            'label': 'Confused Student'
        },
        {
            'accuracy': 0.30,
            'avg_time_per_question': 100,
            'skip_count': 5,
            'hint_count': 2,
            'attempt_count': 4,
            'label': 'Frustrated Student'
        },
        {
            'accuracy': 0.88,
            'avg_time_per_question': 8,
            'skip_count': 6,
            'hint_count': 0,
            'attempt_count': 1,
            'label': 'Bored Student'
        }
    ]
    
    for sample in demo_samples:
        label = sample.pop('label')
        result = system.predict_and_act(sample, explore=False)
        
        print(f"\n{label}:")
        print(f"  Emotion: {result['emotion']}")
        print(f"  Confidence: {max(result['emotion_proba'].values()):.1%}")
        print(f"  Performance: {result['performance_level']}")
        print(f"  Action: {result['action']}")
        print(f"  Reasoning: {result['reasoning']}")
    
    print("\n" + "="*70)
    print("TRAINING COMPLETE!")
    print("="*70)
    print("\nNext steps:")
    print("  1. Review visualizations in visualizations/ directory")
    print("  2. Run API server: python -m src.api")
    print("  3. Test predictions at http://localhost:8000/docs")
    print()


if __name__ == "__main__":
    main()
