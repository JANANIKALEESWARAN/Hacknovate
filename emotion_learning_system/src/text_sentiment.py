"""
Text-Based Sentiment Analysis Module
Analyzes student text responses (chat messages, answers, feedback) to extract emotional signals.
Integrates with the emotion classifier to enhance emotion detection accuracy.
"""

import re
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
from collections import defaultdict


class TextSentimentAnalyzer:
    """
    Analyzes text for sentiment and emotional indicators.
    
    Uses a combination of:
    - Lexicon-based sentiment scoring
    - Emotion keyword detection
    - Linguistic pattern analysis (punctuation, caps, etc.)
    
    Can be enhanced with transformers/BERT for production use.
    """
    
    # Emotion-specific keyword lexicons
    EMOTION_LEXICONS = {
        'engaged': [
            'interesting', 'love', 'great', 'awesome', 'cool', 'amazing',
            'understand', 'got it', 'makes sense', 'learned', 'enjoy',
            'fun', 'exciting', 'helpful', 'clear', 'good', 'nice', 'yes',
            'thank', 'thanks', 'perfect', 'excellent', 'wonderful'
        ],
        'confused': [
            'confused', 'dont understand', "don't understand", 'unclear',
            'what', 'why', 'how', 'lost', 'stuck', 'help', 'explain',
            'huh', 'wait', "i don't get", 'not sure', 'difficult',
            'hard', 'complicated', 'confusing', '?', 'which', 'where'
        ],
        'frustrated': [
            'frustrated', 'annoying', 'annoyed', 'hate', 'stupid',
            'impossible', 'give up', 'quit', 'cant', "can't", 'wont work',
            "won't work", 'broken', 'wrong', 'unfair', 'ridiculous',
            'ugh', 'argh', 'terrible', 'awful', 'useless', 'waste',
            'angry', 'mad', '!', 'again', 'still'
        ],
        'bored': [
            'bored', 'boring', 'easy', 'too easy', 'already know',
            'skip', 'next', 'whatever', 'meh', 'tired', 'sleepy',
            'pointless', 'why do i need', 'done', 'finish', 'hurry',
            'repetitive', 'same', 'yawn', 'zz', 'zzz'
        ]
    }
    
    # Sentiment words with polarity scores (-1 to +1)
    SENTIMENT_LEXICON = {
        # Positive words
        'good': 0.7, 'great': 0.9, 'excellent': 1.0, 'amazing': 1.0,
        'love': 0.9, 'like': 0.5, 'enjoy': 0.7, 'happy': 0.8,
        'thank': 0.6, 'thanks': 0.6, 'helpful': 0.7, 'clear': 0.6,
        'understand': 0.5, 'easy': 0.4, 'fun': 0.8, 'interesting': 0.7,
        'perfect': 1.0, 'awesome': 0.9, 'cool': 0.6, 'nice': 0.5,
        'yes': 0.3, 'ok': 0.1, 'okay': 0.1, 'sure': 0.2,
        
        # Negative words
        'bad': -0.7, 'terrible': -0.9, 'awful': -0.9, 'hate': -1.0,
        'dislike': -0.6, 'boring': -0.5, 'confused': -0.4, 'stuck': -0.5,
        'frustrated': -0.7, 'annoying': -0.6, 'annoyed': -0.6,
        'difficult': -0.3, 'hard': -0.3, 'impossible': -0.8,
        'wrong': -0.5, 'broken': -0.6, 'useless': -0.8, 'stupid': -0.7,
        'no': -0.2, 'not': -0.1, 'never': -0.4, 'cant': -0.3,
        "can't": -0.3, 'wont': -0.3, "won't": -0.3
    }
    
    # Intensifiers that modify sentiment strength
    INTENSIFIERS = {
        'very': 1.5, 'really': 1.5, 'so': 1.4, 'extremely': 2.0,
        'super': 1.6, 'totally': 1.5, 'absolutely': 1.8, 'completely': 1.7,
        'quite': 1.2, 'pretty': 1.2, 'somewhat': 0.8, 'slightly': 0.5,
        'a bit': 0.6, 'kind of': 0.7, 'sort of': 0.7
    }
    
    # Negators that flip sentiment
    NEGATORS = ['not', "n't", 'never', 'no', 'neither', 'nobody', 'nothing', 'nowhere']
    
    def __init__(self, use_transformers: bool = False):
        """
        Initialize the sentiment analyzer.
        
        Args:
            use_transformers: If True, use transformer models for better accuracy.
                             Requires additional dependencies (transformers, torch).
        """
        self.use_transformers = use_transformers
        self.transformer_model = None
        
        if use_transformers:
            self._load_transformer_model()
    
    def _load_transformer_model(self):
        """Load transformer-based sentiment model (optional enhancement)."""
        try:
            from transformers import pipeline
            self.transformer_model = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english"
            )
            print("Transformer model loaded successfully")
        except ImportError:
            print("Warning: transformers not installed. Using lexicon-based analysis only.")
            self.use_transformers = False
        except Exception as e:
            print(f"Warning: Failed to load transformer model: {e}")
            self.use_transformers = False
    
    def preprocess_text(self, text: str) -> str:
        """
        Clean and normalize text for analysis.
        
        Args:
            text: Raw input text
            
        Returns:
            Cleaned, lowercase text
        """
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Normalize contractions
        contractions = {
            "don't": "do not", "doesn't": "does not", "didn't": "did not",
            "can't": "cannot", "won't": "will not", "wouldn't": "would not",
            "couldn't": "could not", "shouldn't": "should not",
            "i'm": "i am", "you're": "you are", "it's": "it is",
            "that's": "that is", "what's": "what is", "let's": "let us",
            "i've": "i have", "you've": "you have", "we've": "we have",
            "i'd": "i would", "you'd": "you would", "he'd": "he would",
            "i'll": "i will", "you'll": "you will", "we'll": "we will"
        }
        for contraction, expansion in contractions.items():
            text = text.replace(contraction, expansion)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze overall sentiment of text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dict with:
                - polarity: float (-1 to 1, negative to positive)
                - subjectivity: float (0 to 1, objective to subjective)
                - confidence: float (0 to 1)
        """
        if not text or not text.strip():
            return {'polarity': 0.0, 'subjectivity': 0.5, 'confidence': 0.0}
        
        text = self.preprocess_text(text)
        words = text.split()
        
        # Calculate lexicon-based sentiment
        polarity_scores = []
        subjectivity_indicators = 0
        
        for i, word in enumerate(words):
            # Check for sentiment words
            if word in self.SENTIMENT_LEXICON:
                score = self.SENTIMENT_LEXICON[word]
                
                # Check for preceding intensifier
                if i > 0 and words[i-1] in self.INTENSIFIERS:
                    score *= self.INTENSIFIERS[words[i-1]]
                
                # Check for negation
                if i > 0 and any(neg in words[i-1] for neg in self.NEGATORS):
                    score *= -0.8  # Flip and slightly reduce magnitude
                elif i > 1 and any(neg in words[i-2] for neg in self.NEGATORS):
                    score *= -0.6  # Weaker negation effect
                
                polarity_scores.append(np.clip(score, -1, 1))
                subjectivity_indicators += 1
        
        # Calculate aggregated scores
        if polarity_scores:
            polarity = np.mean(polarity_scores)
            confidence = min(1.0, len(polarity_scores) / 5)  # More words = more confidence
        else:
            polarity = 0.0
            confidence = 0.2
        
        # Subjectivity: ratio of sentiment-bearing words
        subjectivity = min(1.0, subjectivity_indicators / max(len(words), 1) * 3)
        
        # Enhance with transformers if available
        if self.use_transformers and self.transformer_model:
            try:
                result = self.transformer_model(text[:512])[0]  # Truncate for model
                transformer_polarity = result['score'] if result['label'] == 'POSITIVE' else -result['score']
                # Blend lexicon and transformer results
                polarity = 0.4 * polarity + 0.6 * transformer_polarity
                confidence = min(1.0, confidence + 0.3)
            except Exception:
                pass  # Fall back to lexicon-only
        
        return {
            'polarity': round(polarity, 3),
            'subjectivity': round(subjectivity, 3),
            'confidence': round(confidence, 3)
        }
    
    def detect_emotion_signals(self, text: str) -> Dict[str, float]:
        """
        Detect emotion-specific signals in text.
        
        Args:
            text: Input text
            
        Returns:
            Dict mapping emotion names to signal strength (0-1)
        """
        if not text:
            return {'engaged': 0.0, 'confused': 0.0, 'frustrated': 0.0, 'bored': 0.0}
        
        text = self.preprocess_text(text)
        text_lower = text.lower()
        
        emotion_scores = {}
        
        for emotion, keywords in self.EMOTION_LEXICONS.items():
            score = 0
            matches = 0
            
            for keyword in keywords:
                if keyword in text_lower:
                    matches += 1
                    # Weight by keyword specificity (longer = more specific)
                    score += 1 + (len(keyword) / 20)
            
            # Normalize score
            emotion_scores[emotion] = min(1.0, score / 5)
        
        # Analyze linguistic patterns
        patterns = self._analyze_linguistic_patterns(text)
        
        # Adjust scores based on patterns
        if patterns['excessive_punctuation']:
            emotion_scores['frustrated'] = min(1.0, emotion_scores['frustrated'] + 0.2)
        if patterns['all_caps_ratio'] > 0.3:
            emotion_scores['frustrated'] = min(1.0, emotion_scores['frustrated'] + 0.3)
        if patterns['question_marks'] > 1:
            emotion_scores['confused'] = min(1.0, emotion_scores['confused'] + 0.2)
        if patterns['word_count'] < 3 and not patterns['question_marks']:
            emotion_scores['bored'] = min(1.0, emotion_scores['bored'] + 0.15)
        
        return emotion_scores
    
    def _analyze_linguistic_patterns(self, text: str) -> Dict[str, any]:
        """
        Analyze linguistic patterns that indicate emotional state.
        
        Args:
            text: Input text
            
        Returns:
            Dict with pattern indicators
        """
        original_text = text  # Keep original for case analysis
        
        # Count various patterns
        exclamation_count = text.count('!')
        question_count = text.count('?')
        word_count = len(text.split())
        
        # All caps detection (excluding short words)
        words = original_text.split()
        caps_words = sum(1 for w in words if w.isupper() and len(w) > 2)
        caps_ratio = caps_words / max(len(words), 1)
        
        # Repeated punctuation (!!!, ???, etc.)
        repeated_punct = len(re.findall(r'[!?]{2,}', text))
        
        # Elongated words (sooooo, nooooo)
        elongated = len(re.findall(r'(.)\1{2,}', text))
        
        return {
            'exclamation_marks': exclamation_count,
            'question_marks': question_count,
            'word_count': word_count,
            'all_caps_ratio': caps_ratio,
            'excessive_punctuation': repeated_punct > 0 or exclamation_count > 2,
            'elongated_words': elongated > 0
        }
    
    def extract_features(self, text: str) -> Dict[str, float]:
        """
        Extract numerical features from text for ML model integration.
        
        Args:
            text: Input text
            
        Returns:
            Dict with numerical features suitable for ML models
        """
        sentiment = self.analyze_sentiment(text)
        emotion_signals = self.detect_emotion_signals(text)
        patterns = self._analyze_linguistic_patterns(text)
        
        return {
            # Sentiment features
            'text_polarity': sentiment['polarity'],
            'text_subjectivity': sentiment['subjectivity'],
            'text_confidence': sentiment['confidence'],
            
            # Emotion signal features
            'text_engaged_signal': emotion_signals['engaged'],
            'text_confused_signal': emotion_signals['confused'],
            'text_frustrated_signal': emotion_signals['frustrated'],
            'text_bored_signal': emotion_signals['bored'],
            
            # Linguistic pattern features
            'text_question_ratio': patterns['question_marks'] / max(patterns['word_count'], 1),
            'text_exclamation_ratio': patterns['exclamation_marks'] / max(patterns['word_count'], 1),
            'text_caps_ratio': patterns['all_caps_ratio'],
            'text_word_count': min(patterns['word_count'] / 50, 1.0),  # Normalized
            
            # Derived features
            'text_frustration_indicator': min(1.0, (
                patterns['all_caps_ratio'] * 0.4 +
                (1 if patterns['excessive_punctuation'] else 0) * 0.3 +
                emotion_signals['frustrated'] * 0.3
            )),
            'text_confusion_indicator': min(1.0, (
                patterns['question_marks'] / max(patterns['word_count'], 1) * 0.4 +
                emotion_signals['confused'] * 0.6
            ))
        }
    
    def analyze_conversation(self, messages: List[str]) -> Dict[str, any]:
        """
        Analyze a sequence of messages for emotional trajectory.
        
        Args:
            messages: List of text messages in chronological order
            
        Returns:
            Dict with conversation-level analysis
        """
        if not messages:
            return {
                'avg_polarity': 0.0,
                'polarity_trend': 0.0,
                'dominant_emotion': 'neutral',
                'emotion_stability': 1.0
            }
        
        polarities = []
        emotion_history = defaultdict(list)
        
        for msg in messages:
            sentiment = self.analyze_sentiment(msg)
            polarities.append(sentiment['polarity'])
            
            emotions = self.detect_emotion_signals(msg)
            for emotion, score in emotions.items():
                emotion_history[emotion].append(score)
        
        # Calculate trend (positive = improving, negative = declining)
        if len(polarities) >= 2:
            trend = polarities[-1] - polarities[0]
        else:
            trend = 0.0
        
        # Find dominant emotion
        avg_emotions = {e: np.mean(scores) for e, scores in emotion_history.items()}
        dominant = max(avg_emotions.items(), key=lambda x: x[1])
        
        # Calculate stability (low variance = stable)
        stability = 1.0 - min(1.0, np.std(polarities) * 2) if len(polarities) > 1 else 1.0
        
        return {
            'avg_polarity': round(np.mean(polarities), 3),
            'polarity_trend': round(trend, 3),
            'dominant_emotion': dominant[0] if dominant[1] > 0.2 else 'neutral',
            'emotion_stability': round(stability, 3),
            'message_count': len(messages)
        }


# Convenience function for quick sentiment analysis
def analyze_text(text: str, use_transformers: bool = False) -> Dict[str, any]:
    """
    Quick sentiment and emotion analysis of text.
    
    Args:
        text: Input text
        use_transformers: Whether to use transformer models
        
    Returns:
        Combined sentiment and emotion analysis results
    """
    analyzer = TextSentimentAnalyzer(use_transformers=use_transformers)
    
    return {
        'sentiment': analyzer.analyze_sentiment(text),
        'emotions': analyzer.detect_emotion_signals(text),
        'features': analyzer.extract_features(text)
    }


if __name__ == "__main__":
    # Test the analyzer
    analyzer = TextSentimentAnalyzer()
    
    test_texts = [
        "I love this! It's so interesting and fun!",
        "I don't understand this at all. What does this mean???",
        "This is SO FRUSTRATING!!! Nothing works!!!",
        "ok whatever, this is boring",
        "Thanks, that really helped me understand better."
    ]
    
    print("=" * 60)
    print("Text Sentiment Analysis Test")
    print("=" * 60)
    
    for text in test_texts:
        print(f"\nText: '{text}'")
        result = analyze_text(text)
        print(f"  Sentiment: polarity={result['sentiment']['polarity']:.2f}")
        print(f"  Emotions: {result['emotions']}")
