"""
FastAPI Backend Service for Emotion-Aware Adaptive Learning System
Exposes REST API endpoints for emotion prediction and action selection
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
import logging
from pathlib import Path
import json
import sys

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our ML/RL components
try:
    from src.emotion_classifier import EmotionClassifier
    from src.learning_system import AdaptiveLearningSystem
    from src.text_sentiment import TextSentimentAnalyzer, analyze_text
    from src.pattern_config import PatternConfiguration, RealDataPatternLearner
except ImportError:
    # Fallback for different import paths
    from emotion_classifier import EmotionClassifier
    from learning_system import AdaptiveLearningSystem
    try:
        from text_sentiment import TextSentimentAnalyzer, analyze_text
        from pattern_config import PatternConfiguration, RealDataPatternLearner
    except ImportError:
        TextSentimentAnalyzer = None
        analyze_text = None
        PatternConfiguration = None
        RealDataPatternLearner = None


# ============= Pydantic Models =============

class InteractionData(BaseModel):
    """
    Student interaction data from frontend.
    Represents behavioral signals about current learning state.
    Now supports optional text input for sentiment analysis.
    """
    accuracy: float = Field(..., ge=0.0, le=1.0, description="Accuracy score (0-1)")
    avg_time_per_question: float = Field(
        ..., 
        ge=0.0, 
        description="Average time spent per question (seconds)"
    )
    skip_count: int = Field(..., ge=0, description="Number of skipped questions")
    hint_count: int = Field(..., ge=0, description="Number of hints used")
    attempt_count: int = Field(default=1, ge=1, description="Number of attempts")
    
    # NEW: Optional text input for sentiment analysis
    text: Optional[str] = Field(
        default=None,
        description="Student's text input (chat message, answer, feedback) for sentiment analysis"
    )
    
    # NEW: Optional pre-computed text features
    text_polarity: Optional[float] = Field(
        default=None,
        ge=-1.0, le=1.0,
        description="Pre-computed text polarity (-1 to 1)"
    )
    text_subjectivity: Optional[float] = Field(
        default=None,
        ge=0.0, le=1.0,
        description="Pre-computed text subjectivity (0 to 1)"
    )
    
    @validator('accuracy')
    def validate_accuracy(cls, v):
        """Ensure accuracy is within valid range."""
        if v < 0.0 or v > 1.0:
            raise ValueError('Accuracy must be between 0.0 and 1.0')
        return v


class TextAnalysisRequest(BaseModel):
    """Request for text-only sentiment analysis."""
    text: str = Field(..., min_length=1, description="Text to analyze")
    include_features: bool = Field(default=True, description="Include ML features in response")


class TextAnalysisResponse(BaseModel):
    """Response from text analysis endpoint."""
    sentiment: Dict[str, float] = Field(..., description="Sentiment scores (polarity, subjectivity, confidence)")
    emotions: Dict[str, float] = Field(..., description="Emotion signal strengths")
    features: Optional[Dict[str, float]] = Field(None, description="ML-ready features")


class PredictionResponse(BaseModel):
    """Response from prediction endpoint."""
    emotion: str = Field(..., description="Predicted emotion label")
    emotion_probabilities: Dict[str, float] = Field(
        ..., 
        description="Confidence scores for each emotion"
    )
    action: str = Field(..., description="Recommended teaching action")
    action_id: int = Field(..., description="Action ID (0-3)")
    performance_level: str = Field(..., description="Performance level (Low/Medium/High)")
    reasoning: str = Field(..., description="Explanation for the recommendation")
    text_analysis: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Text sentiment analysis results (if text was provided)"
    )


class UpdateResponse(BaseModel):
    """Response from update endpoint."""
    reward: float = Field(..., description="Reward calculated for this transition")
    q_table_sample: Dict[str, Any] = Field(
        ..., 
        description="Sample of current Q-table state"
    )
    message: str = Field(..., description="Status message")


# ============= FastAPI App =============

app = FastAPI(
    title="Emotion-Aware Adaptive Learning System",
    description="ML + RL backend for intelligent tutoring",
    version="1.0.0"
)

# Global system instance
learning_system = None


# ============= Initialization =============

def initialize_system(emotion_classifier_path: Optional[Path] = None):
    """
    Initialize the learning system with pre-trained models.
    
    Args:
        emotion_classifier_path: path to saved classifier model
    """
    global learning_system
    
    logger.info("Initializing Emotion-Aware Adaptive Learning System...")
    
    # Load or create emotion classifier
    if emotion_classifier_path and Path(emotion_classifier_path).exists():
        try:
            classifier = EmotionClassifier.load(emotion_classifier_path)
            logger.info(f"Loaded emotion classifier from {emotion_classifier_path}")
        except Exception as e:
            logger.warning(f"Failed to load classifier: {e}. Using untrained classifier.")
            classifier = EmotionClassifier()
    else:
        # For demo purposes, create an untrained classifier
        # In production, this should fail or require training first
        logger.warning("No pre-trained classifier found. Using untrained model.")
        classifier = EmotionClassifier()
    
    # Create learning system
    learning_system = AdaptiveLearningSystem(emotion_classifier=classifier)
    logger.info("System initialized successfully")


@app.on_event("startup")
async def startup():
    """Initialize system on startup."""
    # Try to load trained model from default path
    model_path = Path(__file__).parent.parent / "models" / "emotion_classifier.pkl"
    initialize_system(emotion_classifier_path=model_path)


# ============= API Endpoints =============

@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict(data: InteractionData):
    """
    Predict student emotion and recommend teaching action.
    
    This endpoint performs the main inference pipeline:
    1. Infers emotional state from interaction data
    2. Determines performance level based on accuracy
    3. Selects optimal teaching action using RL policy
    
    Args:
        data: InteractionData with accuracy, time, skips, hints, attempts
    
    Returns:
        PredictionResponse with emotion, action, and reasoning
    """
    if learning_system is None:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    try:
        # Convert Pydantic model to dict for processing
        interaction_dict = data.dict()
        
        # Perform text analysis if text is provided
        text_analysis = None
        if data.text and TextSentimentAnalyzer:
            try:
                analyzer = TextSentimentAnalyzer()
                text_analysis = {
                    'sentiment': analyzer.analyze_sentiment(data.text),
                    'emotions': analyzer.detect_emotion_signals(data.text)
                }
                # Add text features to interaction data for enhanced prediction
                text_features = analyzer.extract_features(data.text)
                interaction_dict.update(text_features)
            except Exception as e:
                logger.warning(f"Text analysis failed: {e}")
        
        # Get prediction
        result = learning_system.predict_and_act(
            interaction_dict,
            explore=True  # Use exploration during normal operation
        )
        
        # Format response
        response = PredictionResponse(
            emotion=result['emotion'],
            emotion_probabilities=result['emotion_proba'],
            action=result['action'],
            action_id=result['action_id'],
            performance_level=result['performance_level'],
            reasoning=result['reasoning'],
            text_analysis=text_analysis
        )
        
        logger.info(f"Prediction: {result['emotion']} -> Action: {result['action']}")
        return response
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        # Fail-safe: return default safe action (encouragement)
        logger.warning("Using fail-safe action: Encouragement")
        return PredictionResponse(
            emotion="Unknown",
            emotion_probabilities={},
            action="Encourage / Motivation",
            action_id=2,
            performance_level="Medium",
            reasoning="System encountered an error. Providing encouragement as safe default."
        )


@app.post("/update", response_model=UpdateResponse, tags=["Learning"])
async def update(
    prev_data: InteractionData,
    action_id: int,
    new_data: InteractionData,
    skip_count: int = 0
):
    """
    Update RL agent based on student response to recommended action.
    
    This endpoint enables the system to learn from feedback:
    1. Calculates reward based on performance change and emotion shift
    2. Updates Q-values for the action taken
    3. Returns updated Q-table sample
    
    Args:
        prev_data: interaction data before action was taken
        action_id: ID of the action that was recommended (0-3)
        new_data: interaction data after action and student response
        skip_count: number of skips in this learning session
    
    Returns:
        UpdateResponse with reward and Q-table sample
    """
    if learning_system is None:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    # Validate action_id
    if action_id < 0 or action_id > 3:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid action_id: {action_id}. Must be 0-3."
        )
    
    try:
        # Update RL agent and get reward
        reward = learning_system.update_from_feedback(
            prev_interaction=prev_data.dict(),
            action_taken=action_id,
            new_interaction=new_data.dict(),
            skip_count=skip_count
        )
        
        # Get Q-table sample for transparency
        q_summary = learning_system.rl_agent.get_q_table_summary()
        # Limit to first 3 states for response size
        sample = dict(list(q_summary.items())[:3])
        
        response = UpdateResponse(
            reward=reward,
            q_table_sample=sample,
            message=f"RL agent updated with reward={reward:.3f}"
        )
        
        logger.info(f"RL Update: action={action_id}, reward={reward:.3f}")
        return response
    
    except Exception as e:
        logger.error(f"Update error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status", tags=["System"])
async def get_status():
    """
    Get system status and statistics.
    
    Returns information about model training, RL agent learning progress, etc.
    """
    if learning_system is None:
        return {"status": "not_initialized"}
    
    classifier_status = "trained" if learning_system.emotion_classifier.is_fitted else "untrained"
    rl_stats = learning_system.rl_agent
    
    return {
        "status": "ready",
        "emotion_classifier": {
            "status": classifier_status,
            "model_type": learning_system.emotion_classifier.model_type
        },
        "rl_agent": {
            "episodes_completed": rl_stats.episode_count,
            "updates_performed": rl_stats.update_count,
            "current_epsilon": f"{rl_stats.epsilon:.4f}",
            "avg_episode_reward": (
                round(sum(rl_stats.episode_rewards) / len(rl_stats.episode_rewards), 3)
                if rl_stats.episode_rewards else 0
            )
        },
        "q_table_states": len(rl_stats.q_table)
    }


@app.get("/health", tags=["System"])
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}


# ============= Text Analysis Endpoints =============

@app.post("/analyze-text", response_model=TextAnalysisResponse, tags=["Text Analysis"])
async def analyze_text_endpoint(request: TextAnalysisRequest):
    """
    Analyze text for sentiment and emotion signals.
    
    This endpoint performs text-based sentiment analysis independently
    of behavioral features. Useful for:
    - Analyzing student chat messages
    - Processing written answers/feedback
    - Pre-computing text features for batch processing
    
    Args:
        request: TextAnalysisRequest with text to analyze
    
    Returns:
        TextAnalysisResponse with sentiment, emotions, and optional features
    """
    if not TextSentimentAnalyzer:
        raise HTTPException(
            status_code=501, 
            detail="Text analysis not available. Install required dependencies."
        )
    
    try:
        analyzer = TextSentimentAnalyzer()
        
        sentiment = analyzer.analyze_sentiment(request.text)
        emotions = analyzer.detect_emotion_signals(request.text)
        features = analyzer.extract_features(request.text) if request.include_features else None
        
        return TextAnalysisResponse(
            sentiment=sentiment,
            emotions=emotions,
            features=features
        )
    
    except Exception as e:
        logger.error(f"Text analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-conversation", tags=["Text Analysis"])
async def analyze_conversation(messages: List[str]):
    """
    Analyze a sequence of messages for emotional trajectory.
    
    Useful for understanding how student emotion evolves over
    a conversation or learning session.
    
    Args:
        messages: List of text messages in chronological order
    
    Returns:
        Conversation-level analysis including trend and stability
    """
    if not TextSentimentAnalyzer:
        raise HTTPException(
            status_code=501,
            detail="Text analysis not available"
        )
    
    try:
        analyzer = TextSentimentAnalyzer()
        result = analyzer.analyze_conversation(messages)
        return result
    
    except Exception as e:
        logger.error(f"Conversation analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Error Handlers =============

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors gracefully."""
    logger.error(f"Validation error: {str(exc)}")
    return {
        "detail": str(exc),
        "type": "validation_error"
    }


# ============= Root Endpoint =============

@app.get("/", tags=["Info"])
async def root():
    """API information endpoint."""
    return {
        "name": "Emotion-Aware Adaptive Learning System",
        "version": "1.0.0",
        "endpoints": {
            "predict": "/predict (POST)",
            "update": "/update (POST)",
            "status": "/status (GET)",
            "health": "/health (GET)",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run with: python -m src.api --reload
    uvicorn.run(app, host="0.0.0.0", port=8000)
