"""
Synthetic Data Generation for Training and Testing
Creates realistic student interaction patterns for different emotional states
"""

import numpy as np
import pandas as pd
from pathlib import Path


def generate_synthetic_data(n_samples_per_emotion=100, random_state=42):
    """
    Generate synthetic student interaction data with labels.
    
    Each emotion class has characteristic patterns:
    - Engaged: high accuracy, normal time, low skips/hints
    - Confused: medium accuracy, high time (thinking), medium hints
    - Frustrated: low accuracy, very high time, high skips
    - Bored: high accuracy, very low time, high skips
    
    Args:
        n_samples_per_emotion: samples per emotion class
        random_state: numpy random seed
    
    Returns:
        (X, y) where X is feature array, y is labels
    """
    np.random.seed(random_state)
    
    X_list = []
    y_list = []
    
    # Emotion 0: Engaged
    # Characteristics: good accuracy, normal time, minimal hints/skips
    for _ in range(n_samples_per_emotion):
        accuracy = np.random.normal(0.8, 0.1)
        avg_time = np.random.normal(30, 10)  # seconds
        skip_count = np.random.randint(0, 2)
        hint_count = np.random.randint(0, 2)
        attempt_count = np.random.randint(1, 3)
        
        X_list.append([
            np.clip(accuracy, 0, 1),
            max(5, avg_time),
            skip_count,
            hint_count,
            attempt_count
        ])
        y_list.append(0)
    
    # Emotion 1: Confused
    # Characteristics: moderate accuracy, high time (struggling), many hints
    for _ in range(n_samples_per_emotion):
        accuracy = np.random.normal(0.5, 0.15)
        avg_time = np.random.normal(60, 20)  # longer, thinking time
        skip_count = np.random.randint(0, 3)
        hint_count = np.random.randint(2, 6)  # seeking help
        attempt_count = np.random.randint(2, 5)
        
        X_list.append([
            np.clip(accuracy, 0, 1),
            max(5, avg_time),
            skip_count,
            hint_count,
            attempt_count
        ])
        y_list.append(1)
    
    # Emotion 2: Frustrated
    # Characteristics: low accuracy, very high time, many skips, some hints
    for _ in range(n_samples_per_emotion):
        accuracy = np.random.normal(0.35, 0.15)
        avg_time = np.random.normal(90, 30)  # very high time
        skip_count = np.random.randint(3, 8)  # giving up
        hint_count = np.random.randint(1, 4)
        attempt_count = np.random.randint(3, 6)
        
        X_list.append([
            np.clip(accuracy, 0, 1),
            max(5, avg_time),
            skip_count,
            hint_count,
            attempt_count
        ])
        y_list.append(2)
    
    # Emotion 3: Bored
    # Characteristics: high accuracy, very low time, many skips (rushing through)
    for _ in range(n_samples_per_emotion):
        accuracy = np.random.normal(0.85, 0.1)
        avg_time = np.random.normal(10, 5)  # very fast, not engaged
        skip_count = np.random.randint(3, 8)  # skipping questions
        hint_count = np.random.randint(0, 1)  # doesn't need help
        attempt_count = np.random.randint(1, 2)
        
        X_list.append([
            np.clip(accuracy, 0, 1),
            max(5, avg_time),
            skip_count,
            hint_count,
            attempt_count
        ])
        y_list.append(3)
    
    return np.array(X_list), np.array(y_list)


def save_training_data(X, y, output_path='data/training_data.csv'):
    """Save synthetic data to CSV for reference."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    df = pd.DataFrame(
        X,
        columns=['accuracy', 'avg_time_per_question', 'skip_count', 'hint_count', 'attempt_count']
    )
    df['emotion_label'] = y
    
    emotion_map = {0: 'Engaged', 1: 'Confused', 2: 'Frustrated', 3: 'Bored'}
    df['emotion_name'] = df['emotion_label'].map(emotion_map)
    
    df.to_csv(output_path, index=False)
    print(f"Training data saved to {output_path}")
    print(f"Shape: {df.shape}")
    print(f"\nClass distribution:\n{df['emotion_name'].value_counts()}")
    
    return df


def load_training_data(filepath='data/training_data.csv'):
    """Load training data from CSV."""
    df = pd.read_csv(filepath)
    X = df[['accuracy', 'avg_time_per_question', 'skip_count', 'hint_count', 'attempt_count']].values
    y = df['emotion_label'].values
    return X, y


def generate_interaction_samples():
    """
    Generate sample interaction data for API testing.
    
    Returns:
        list of dicts with interaction features
    """
    samples = [
        # Engaged student
        {'accuracy': 0.85, 'avg_time_per_question': 25, 'skip_count': 0, 'hint_count': 1, 'attempt_count': 1},
        # Confused student
        {'accuracy': 0.45, 'avg_time_per_question': 75, 'skip_count': 1, 'hint_count': 4, 'attempt_count': 3},
        # Frustrated student
        {'accuracy': 0.30, 'avg_time_per_question': 100, 'skip_count': 5, 'hint_count': 2, 'attempt_count': 4},
        # Bored student
        {'accuracy': 0.88, 'avg_time_per_question': 8, 'skip_count': 6, 'hint_count': 0, 'attempt_count': 1},
        # Average student
        {'accuracy': 0.60, 'avg_time_per_question': 40, 'skip_count': 2, 'hint_count': 2, 'attempt_count': 2},
    ]
    return samples


if __name__ == "__main__":
    # Generate and save training data
    print("Generating synthetic training data...")
    X, y = generate_synthetic_data(n_samples_per_emotion=100)
    print(f"Generated {len(X)} samples with {len(np.unique(y))} emotion classes")
    
    # Save to file
    save_training_data(X, y)
    
    # Show sample interactions
    print("\nSample interaction data for API testing:")
    for i, sample in enumerate(generate_interaction_samples()):
        print(f"{i+1}. {sample}")
