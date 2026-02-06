"""
Configurable Data Patterns for Real Student Data
Allows customization of emotion detection patterns based on actual student behavior.
Supports loading patterns from JSON configuration files.
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict, field


@dataclass
class EmotionPattern:
    """
    Defines the behavioral pattern for a specific emotion.
    
    Each attribute has a mean and standard deviation to capture
    the typical range of values for that emotion.
    """
    name: str
    
    # Accuracy patterns (0-1)
    accuracy_mean: float = 0.5
    accuracy_std: float = 0.15
    
    # Time per question (seconds)
    time_mean: float = 30.0
    time_std: float = 15.0
    
    # Skip behavior
    skip_mean: float = 1.0
    skip_std: float = 1.0
    skip_min: int = 0
    skip_max: int = 10
    
    # Hint usage
    hint_mean: float = 1.0
    hint_std: float = 1.0
    hint_min: int = 0
    hint_max: int = 10
    
    # Attempt count
    attempt_mean: float = 2.0
    attempt_std: float = 1.0
    attempt_min: int = 1
    attempt_max: int = 10
    
    # Text sentiment patterns (optional)
    text_polarity_mean: float = 0.0
    text_polarity_std: float = 0.3
    
    # Weights for feature importance (customizable)
    feature_weights: Dict[str, float] = field(default_factory=lambda: {
        'accuracy': 1.0,
        'time': 1.0,
        'skip': 1.0,
        'hint': 1.0,
        'attempt': 1.0,
        'text_polarity': 0.5
    })
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'EmotionPattern':
        """Create from dictionary."""
        return cls(**data)


class PatternConfiguration:
    """
    Manages emotion pattern configurations for different contexts.
    
    Supports:
    - Default patterns (synthetic data assumptions)
    - Custom patterns loaded from real data analysis
    - Context-specific patterns (e.g., math vs reading)
    """
    
    # Default patterns based on common assumptions
    DEFAULT_PATTERNS = {
        'Engaged': EmotionPattern(
            name='Engaged',
            accuracy_mean=0.80, accuracy_std=0.10,
            time_mean=30.0, time_std=10.0,
            skip_mean=0.5, skip_std=0.7, skip_min=0, skip_max=2,
            hint_mean=0.5, hint_std=0.7, hint_min=0, hint_max=2,
            attempt_mean=1.5, attempt_std=0.7, attempt_min=1, attempt_max=3,
            text_polarity_mean=0.5, text_polarity_std=0.2
        ),
        'Confused': EmotionPattern(
            name='Confused',
            accuracy_mean=0.50, accuracy_std=0.15,
            time_mean=60.0, time_std=20.0,
            skip_mean=1.0, skip_std=1.0, skip_min=0, skip_max=3,
            hint_mean=3.5, hint_std=1.5, hint_min=2, hint_max=6,
            attempt_mean=3.0, attempt_std=1.0, attempt_min=2, attempt_max=5,
            text_polarity_mean=-0.2, text_polarity_std=0.25
        ),
        'Frustrated': EmotionPattern(
            name='Frustrated',
            accuracy_mean=0.35, accuracy_std=0.15,
            time_mean=90.0, time_std=30.0,
            skip_mean=4.5, skip_std=1.5, skip_min=3, skip_max=8,
            hint_mean=2.0, hint_std=1.0, hint_min=1, hint_max=4,
            attempt_mean=4.0, attempt_std=1.0, attempt_min=3, attempt_max=6,
            text_polarity_mean=-0.6, text_polarity_std=0.2
        ),
        'Bored': EmotionPattern(
            name='Bored',
            accuracy_mean=0.85, accuracy_std=0.10,
            time_mean=10.0, time_std=5.0,
            skip_mean=5.0, skip_std=1.5, skip_min=3, skip_max=8,
            hint_mean=0.3, hint_std=0.5, hint_min=0, hint_max=1,
            attempt_mean=1.2, attempt_std=0.4, attempt_min=1, attempt_max=2,
            text_polarity_mean=-0.1, text_polarity_std=0.3
        )
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize pattern configuration.
        
        Args:
            config_path: Path to JSON configuration file (optional)
        """
        self.patterns: Dict[str, EmotionPattern] = {}
        self.context_patterns: Dict[str, Dict[str, EmotionPattern]] = {}
        self.metadata: Dict[str, Any] = {
            'source': 'default',
            'created_from_samples': 0,
            'contexts': []
        }
        
        if config_path and Path(config_path).exists():
            self.load_from_file(config_path)
        else:
            self._load_defaults()
    
    def _load_defaults(self):
        """Load default patterns."""
        self.patterns = self.DEFAULT_PATTERNS.copy()
        self.metadata['source'] = 'default'
    
    def load_from_file(self, config_path: str) -> bool:
        """
        Load patterns from JSON configuration file.
        
        Args:
            config_path: Path to JSON file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
            
            # Load patterns
            if 'patterns' in data:
                self.patterns = {
                    name: EmotionPattern.from_dict(pattern_data)
                    for name, pattern_data in data['patterns'].items()
                }
            
            # Load context-specific patterns
            if 'context_patterns' in data:
                for context, patterns in data['context_patterns'].items():
                    self.context_patterns[context] = {
                        name: EmotionPattern.from_dict(pattern_data)
                        for name, pattern_data in patterns.items()
                    }
            
            # Load metadata
            if 'metadata' in data:
                self.metadata.update(data['metadata'])
            
            self.metadata['source'] = config_path
            return True
            
        except Exception as e:
            print(f"Warning: Failed to load config from {config_path}: {e}")
            self._load_defaults()
            return False
    
    def save_to_file(self, config_path: str):
        """
        Save current patterns to JSON file.
        
        Args:
            config_path: Path to save JSON file
        """
        data = {
            'patterns': {name: p.to_dict() for name, p in self.patterns.items()},
            'context_patterns': {
                ctx: {name: p.to_dict() for name, p in patterns.items()}
                for ctx, patterns in self.context_patterns.items()
            },
            'metadata': self.metadata
        }
        
        Path(config_path).parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Patterns saved to {config_path}")
    
    def get_pattern(self, emotion: str, context: Optional[str] = None) -> EmotionPattern:
        """
        Get pattern for a specific emotion, optionally context-specific.
        
        Args:
            emotion: Emotion name ('Engaged', 'Confused', etc.)
            context: Optional context name ('math', 'reading', etc.)
            
        Returns:
            EmotionPattern for the specified emotion
        """
        if context and context in self.context_patterns:
            return self.context_patterns[context].get(emotion, self.patterns.get(emotion))
        return self.patterns.get(emotion, self.DEFAULT_PATTERNS['Engaged'])
    
    def update_pattern(self, emotion: str, pattern: EmotionPattern, context: Optional[str] = None):
        """
        Update or add a pattern.
        
        Args:
            emotion: Emotion name
            pattern: EmotionPattern instance
            context: Optional context for context-specific pattern
        """
        if context:
            if context not in self.context_patterns:
                self.context_patterns[context] = {}
            self.context_patterns[context][emotion] = pattern
            if context not in self.metadata['contexts']:
                self.metadata['contexts'].append(context)
        else:
            self.patterns[emotion] = pattern


class RealDataPatternLearner:
    """
    Learns emotion patterns from real student data.
    
    Analyzes labeled data to extract statistical patterns
    that better represent actual student behavior.
    """
    
    def __init__(self):
        """Initialize the pattern learner."""
        self.learned_patterns: Dict[str, EmotionPattern] = {}
        self.sample_counts: Dict[str, int] = {}
    
    def learn_from_data(
        self,
        data: List[Dict],
        label_key: str = 'emotion_label',
        emotion_map: Optional[Dict[int, str]] = None
    ) -> Dict[str, EmotionPattern]:
        """
        Learn patterns from labeled data.
        
        Args:
            data: List of dicts with features and emotion labels
            label_key: Key for emotion label in data dicts
            emotion_map: Optional mapping from numeric labels to emotion names
            
        Returns:
            Dict mapping emotion names to learned patterns
        """
        if emotion_map is None:
            emotion_map = {0: 'Engaged', 1: 'Confused', 2: 'Frustrated', 3: 'Bored'}
        
        # Group data by emotion
        grouped_data: Dict[str, List[Dict]] = {name: [] for name in emotion_map.values()}
        
        for sample in data:
            label = sample.get(label_key)
            if isinstance(label, (int, float)):
                label = int(label)
                emotion_name = emotion_map.get(label)
            else:
                emotion_name = str(label)
            
            if emotion_name in grouped_data:
                grouped_data[emotion_name].append(sample)
        
        # Calculate patterns for each emotion
        for emotion_name, samples in grouped_data.items():
            if not samples:
                continue
            
            pattern = self._calculate_pattern(emotion_name, samples)
            self.learned_patterns[emotion_name] = pattern
            self.sample_counts[emotion_name] = len(samples)
        
        return self.learned_patterns
    
    def _calculate_pattern(self, emotion_name: str, samples: List[Dict]) -> EmotionPattern:
        """
        Calculate statistical pattern from samples.
        
        Args:
            emotion_name: Name of the emotion
            samples: List of samples for this emotion
            
        Returns:
            EmotionPattern with calculated statistics
        """
        # Extract feature arrays
        accuracies = [s.get('accuracy', 0.5) for s in samples]
        times = [s.get('avg_time_per_question', 30) for s in samples]
        skips = [s.get('skip_count', 0) for s in samples]
        hints = [s.get('hint_count', 0) for s in samples]
        attempts = [s.get('attempt_count', 1) for s in samples]
        
        # Calculate text sentiment if available
        text_polarities = [
            s.get('text_polarity', 0.0) 
            for s in samples 
            if 'text_polarity' in s or 'text' in s
        ]
        
        return EmotionPattern(
            name=emotion_name,
            accuracy_mean=float(np.mean(accuracies)),
            accuracy_std=float(np.std(accuracies)),
            time_mean=float(np.mean(times)),
            time_std=float(np.std(times)),
            skip_mean=float(np.mean(skips)),
            skip_std=float(np.std(skips)),
            skip_min=int(np.min(skips)),
            skip_max=int(np.max(skips)),
            hint_mean=float(np.mean(hints)),
            hint_std=float(np.std(hints)),
            hint_min=int(np.min(hints)),
            hint_max=int(np.max(hints)),
            attempt_mean=float(np.mean(attempts)),
            attempt_std=float(np.std(attempts)),
            attempt_min=int(np.min(attempts)),
            attempt_max=int(np.max(attempts)),
            text_polarity_mean=float(np.mean(text_polarities)) if text_polarities else 0.0,
            text_polarity_std=float(np.std(text_polarities)) if text_polarities else 0.3
        )
    
    def learn_from_csv(
        self,
        csv_path: str,
        label_column: str = 'emotion_label',
        emotion_map: Optional[Dict[int, str]] = None
    ) -> Dict[str, EmotionPattern]:
        """
        Learn patterns from CSV file.
        
        Args:
            csv_path: Path to CSV file
            label_column: Name of the label column
            emotion_map: Optional numeric to string mapping
            
        Returns:
            Dict of learned patterns
        """
        import pandas as pd
        
        df = pd.read_csv(csv_path)
        data = df.to_dict('records')
        
        return self.learn_from_data(data, label_key=label_column, emotion_map=emotion_map)
    
    def export_patterns(self, output_path: str):
        """
        Export learned patterns to JSON configuration file.
        
        Args:
            output_path: Path for output JSON file
        """
        config = PatternConfiguration()
        config.patterns = self.learned_patterns.copy()
        config.metadata = {
            'source': 'learned_from_data',
            'created_from_samples': sum(self.sample_counts.values()),
            'sample_counts': self.sample_counts,
            'contexts': []
        }
        config.save_to_file(output_path)


def generate_data_from_patterns(
    patterns: Dict[str, EmotionPattern],
    n_samples_per_emotion: int = 100,
    random_state: int = 42
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate synthetic data using custom patterns.
    
    Args:
        patterns: Dict mapping emotion names to EmotionPattern
        n_samples_per_emotion: Number of samples per emotion
        random_state: Random seed
        
    Returns:
        (X, y) feature array and label array
    """
    np.random.seed(random_state)
    
    emotion_to_id = {'Engaged': 0, 'Confused': 1, 'Frustrated': 2, 'Bored': 3}
    
    X_list = []
    y_list = []
    
    for emotion_name, pattern in patterns.items():
        emotion_id = emotion_to_id.get(emotion_name, 0)
        
        for _ in range(n_samples_per_emotion):
            # Generate features based on pattern statistics
            accuracy = np.clip(
                np.random.normal(pattern.accuracy_mean, pattern.accuracy_std),
                0, 1
            )
            time = max(5, np.random.normal(pattern.time_mean, pattern.time_std))
            skip = np.clip(
                int(np.random.normal(pattern.skip_mean, pattern.skip_std)),
                pattern.skip_min, pattern.skip_max
            )
            hint = np.clip(
                int(np.random.normal(pattern.hint_mean, pattern.hint_std)),
                pattern.hint_min, pattern.hint_max
            )
            attempt = np.clip(
                int(np.random.normal(pattern.attempt_mean, pattern.attempt_std)),
                pattern.attempt_min, pattern.attempt_max
            )
            
            X_list.append([accuracy, time, skip, hint, attempt])
            y_list.append(emotion_id)
    
    return np.array(X_list), np.array(y_list)


if __name__ == "__main__":
    # Demo: Learn patterns from existing data and save configuration
    print("Pattern Configuration Demo")
    print("=" * 50)
    
    # Create default configuration
    config = PatternConfiguration()
    print(f"\nDefault patterns loaded: {list(config.patterns.keys())}")
    
    # Show a pattern
    engaged = config.get_pattern('Engaged')
    print(f"\nEngaged pattern:")
    print(f"  Accuracy: {engaged.accuracy_mean:.2f} ± {engaged.accuracy_std:.2f}")
    print(f"  Time: {engaged.time_mean:.1f}s ± {engaged.time_std:.1f}s")
    print(f"  Skips: {engaged.skip_mean:.1f} ± {engaged.skip_std:.1f}")
    
    # Save to file
    config.save_to_file("models/pattern_config.json")
