"""
Example: Using Enhanced Features
Demonstrates text sentiment analysis and custom pattern configuration
"""

import sys
sys.path.insert(0, '.')

from src.text_sentiment import TextSentimentAnalyzer, analyze_text
from src.pattern_config import PatternConfiguration, RealDataPatternLearner, EmotionPattern


def demo_text_sentiment():
    """Demonstrate text sentiment analysis."""
    print("=" * 60)
    print("TEXT SENTIMENT ANALYSIS DEMO")
    print("=" * 60)
    
    analyzer = TextSentimentAnalyzer()
    
    # Test various student messages
    test_messages = [
        # Engaged
        ("I love this! It's so interesting and helpful!", "Engaged"),
        ("Thanks, that really helped me understand better.", "Engaged"),
        
        # Confused
        ("I don't understand this at all. What does this mean???", "Confused"),
        ("Wait, I'm lost. Can you explain again?", "Confused"),
        
        # Frustrated
        ("This is SO FRUSTRATING!!! Nothing works!!!", "Frustrated"),
        ("I give up. This is impossible and stupid.", "Frustrated"),
        
        # Bored
        ("ok whatever, this is boring", "Bored"),
        ("yeah yeah, next please", "Bored"),
    ]
    
    print("\n--- Analyzing Student Messages ---\n")
    
    for text, expected_emotion in test_messages:
        print(f"Text: '{text}'")
        print(f"  Expected: {expected_emotion}")
        
        # Analyze
        sentiment = analyzer.analyze_sentiment(text)
        emotions = analyzer.detect_emotion_signals(text)
        
        # Find strongest detected emotion
        detected = max(emotions.items(), key=lambda x: x[1])
        
        print(f"  Sentiment: polarity={sentiment['polarity']:.2f}, confidence={sentiment['confidence']:.2f}")
        print(f"  Detected Emotion: {detected[0]} (strength={detected[1]:.2f})")
        print(f"  Match: {'✓' if detected[0].lower() == expected_emotion.lower() else '✗'}")
        print()


def demo_pattern_configuration():
    """Demonstrate pattern configuration for real data."""
    print("\n" + "=" * 60)
    print("PATTERN CONFIGURATION DEMO")
    print("=" * 60)
    
    # Load default patterns
    config = PatternConfiguration()
    print("\n--- Default Patterns ---\n")
    
    for emotion_name, pattern in config.patterns.items():
        print(f"{emotion_name}:")
        print(f"  Accuracy: {pattern.accuracy_mean:.2f} ± {pattern.accuracy_std:.2f}")
        print(f"  Time: {pattern.time_mean:.1f}s ± {pattern.time_std:.1f}s")
        print(f"  Skips: {pattern.skip_mean:.1f} (range: {pattern.skip_min}-{pattern.skip_max})")
        print()
    
    # Create custom pattern for a specific context
    print("\n--- Creating Custom Pattern for Math Context ---\n")
    
    # In math, students might take longer but that doesn't mean confusion
    math_engaged = EmotionPattern(
        name='Engaged',
        accuracy_mean=0.75,  # Math is harder
        accuracy_std=0.15,
        time_mean=45.0,  # Math takes longer
        time_std=15.0,
        skip_mean=0.5,
        skip_std=0.5,
        skip_min=0,
        skip_max=1,
        hint_mean=1.0,  # Some hints are normal in math
        hint_std=1.0,
        hint_min=0,
        hint_max=3
    )
    
    config.update_pattern('Engaged', math_engaged, context='math')
    print(f"Added custom 'math' context with adjusted Engaged pattern")
    print(f"  Math Engaged: accuracy={math_engaged.accuracy_mean}, time={math_engaged.time_mean}s")
    
    # Save configuration
    config.save_to_file('models/custom_patterns.json')
    print("\nConfiguration saved to models/custom_patterns.json")


def demo_real_data_learning():
    """Demonstrate learning patterns from real data."""
    print("\n" + "=" * 60)
    print("LEARNING PATTERNS FROM REAL DATA")
    print("=" * 60)
    
    # Simulate real student data (you would load this from your database)
    real_data = [
        # Engaged students in YOUR platform (example: online quiz)
        {'accuracy': 0.72, 'avg_time_per_question': 25, 'skip_count': 0, 'hint_count': 1, 'attempt_count': 2, 'emotion_label': 0},
        {'accuracy': 0.85, 'avg_time_per_question': 20, 'skip_count': 0, 'hint_count': 0, 'attempt_count': 1, 'emotion_label': 0},
        {'accuracy': 0.68, 'avg_time_per_question': 30, 'skip_count': 1, 'hint_count': 1, 'attempt_count': 2, 'emotion_label': 0},
        
        # Confused students
        {'accuracy': 0.45, 'avg_time_per_question': 50, 'skip_count': 1, 'hint_count': 3, 'attempt_count': 3, 'emotion_label': 1},
        {'accuracy': 0.52, 'avg_time_per_question': 65, 'skip_count': 2, 'hint_count': 4, 'attempt_count': 4, 'emotion_label': 1},
        
        # Frustrated students
        {'accuracy': 0.30, 'avg_time_per_question': 70, 'skip_count': 4, 'hint_count': 2, 'attempt_count': 5, 'emotion_label': 2},
        {'accuracy': 0.25, 'avg_time_per_question': 80, 'skip_count': 5, 'hint_count': 3, 'attempt_count': 6, 'emotion_label': 2},
        
        # Bored students
        {'accuracy': 0.90, 'avg_time_per_question': 8, 'skip_count': 3, 'hint_count': 0, 'attempt_count': 1, 'emotion_label': 3},
        {'accuracy': 0.88, 'avg_time_per_question': 12, 'skip_count': 4, 'hint_count': 0, 'attempt_count': 1, 'emotion_label': 3},
    ]
    
    print(f"\nLearning patterns from {len(real_data)} real samples...")
    
    learner = RealDataPatternLearner()
    learned_patterns = learner.learn_from_data(real_data)
    
    print("\n--- Learned Patterns from Real Data ---\n")
    
    for emotion_name, pattern in learned_patterns.items():
        print(f"{emotion_name} (from {learner.sample_counts[emotion_name]} samples):")
        print(f"  Accuracy: {pattern.accuracy_mean:.2f} ± {pattern.accuracy_std:.2f}")
        print(f"  Time: {pattern.time_mean:.1f}s ± {pattern.time_std:.1f}s")
        print(f"  Skips: {pattern.skip_mean:.1f} (range: {pattern.skip_min}-{pattern.skip_max})")
        print()
    
    # Export learned patterns
    learner.export_patterns('models/learned_patterns.json')
    print("Learned patterns exported to models/learned_patterns.json")


def demo_combined_prediction():
    """Show how text + behavioral features work together."""
    print("\n" + "=" * 60)
    print("COMBINED PREDICTION DEMO")
    print("=" * 60)
    
    # Scenario: Student behavioral data suggests engaged, but text suggests confusion
    
    behavioral_data = {
        'accuracy': 0.75,  # Decent accuracy
        'avg_time_per_question': 35,  # Normal time
        'skip_count': 0,
        'hint_count': 1,
        'attempt_count': 2
    }
    
    student_text = "I got the answer but I'm not sure if I understand why this works?"
    
    print(f"\nBehavioral Data: {behavioral_data}")
    print(f"Student Text: '{student_text}'")
    
    # Analyze text
    analyzer = TextSentimentAnalyzer()
    text_analysis = analyzer.extract_features(student_text)
    
    print(f"\nText Analysis:")
    print(f"  Polarity: {text_analysis['text_polarity']:.2f}")
    print(f"  Confused Signal: {text_analysis['text_confused_signal']:.2f}")
    print(f"  Confusion Indicator: {text_analysis['text_confusion_indicator']:.2f}")
    
    # Combined features for model
    combined_data = {**behavioral_data, **text_analysis}
    print(f"\nCombined feature count: {len(combined_data)}")
    print("\n→ The model can now use BOTH behavioral patterns AND text sentiment")
    print("  to make a more accurate emotion prediction!")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("EMOTION LEARNING SYSTEM - ENHANCED FEATURES DEMO")
    print("=" * 60)
    
    demo_text_sentiment()
    demo_pattern_configuration()
    demo_real_data_learning()
    demo_combined_prediction()
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print("\nNew Features Available:")
    print("1. Text Sentiment Analysis - analyze student messages")
    print("2. Pattern Configuration - customize for your data")
    print("3. Real Data Learning - learn patterns from actual students")
    print("4. Combined Prediction - behavioral + text features")
    print("\nAPI Endpoints:")
    print("- POST /predict - now accepts 'text' field")
    print("- POST /analyze-text - standalone text analysis")
    print("- POST /analyze-conversation - multi-message analysis")
