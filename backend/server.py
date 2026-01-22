"""
Fake Review Detection API Server
FastAPI backend with ML-powered review analysis
"""
from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(
    title="Fake Review Detection API",
    description="ML-powered fake product review detection system",
    version="1.0.0"
)

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import ML predictor after app setup
from ml_models.predictor import predictor


# Pydantic Models
class ReviewInput(BaseModel):
    """Input model for review analysis"""
    text: str = Field(..., min_length=5, max_length=5000, description="Review text to analyze")


class Indicator(BaseModel):
    """Fake review indicator"""
    type: str
    description: str
    severity: str


class PredictionResult(BaseModel):
    """Prediction result model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    original_text: str
    processed_text: str
    prediction: str
    is_fake: bool
    confidence: float
    fake_probability: float
    genuine_probability: float
    model_used: str
    indicators: List[Indicator]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ModelMetrics(BaseModel):
    """Model performance metrics"""
    accuracy: float
    precision: float
    recall: float
    f1_score: float


class AllModelMetrics(BaseModel):
    """All model metrics response"""
    best_model: str
    metrics: dict


class DashboardStats(BaseModel):
    """Dashboard statistics"""
    total_reviews: int
    fake_count: int
    genuine_count: int
    fake_percentage: float
    genuine_percentage: float
    average_confidence: float
    recent_predictions: List[dict]


# API Endpoints
@api_router.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Fake Review Detection API is running", "status": "healthy"}


@api_router.post("/analyze", response_model=PredictionResult)
async def analyze_review(review: ReviewInput):
    """
    Analyze a review for authenticity
    
    - Preprocesses text (lowercasing, tokenization, lemmatization, etc.)
    - Extracts TF-IDF features with n-grams
    - Predicts using best-performing ML model
    - Returns prediction with confidence score
    """
    try:
        # Get prediction from ML model
        result = predictor.predict(review.text)
        
        # Create prediction record
        prediction = PredictionResult(
            original_text=review.text,
            processed_text=result['processed_text'],
            prediction=result['prediction'],
            is_fake=result['is_fake'],
            confidence=result['confidence'],
            fake_probability=result['fake_probability'],
            genuine_probability=result['genuine_probability'],
            model_used=result['model_used'],
            indicators=[Indicator(**ind) for ind in result['indicators']]
        )
        
        # Store in MongoDB
        doc = prediction.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        # Convert indicators to dicts for MongoDB
        doc['indicators'] = [ind.model_dump() if hasattr(ind, 'model_dump') else ind for ind in doc['indicators']]
        await db.predictions.insert_one(doc)
        
        logger.info(f"Analyzed review: {prediction.prediction} ({prediction.confidence}%)")
        
        return prediction
        
    except Exception as e:
        logger.error(f"Error analyzing review: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing review: {str(e)}")


@api_router.get("/predictions", response_model=List[PredictionResult])
async def get_predictions(limit: int = 100, skip: int = 0):
    """Get prediction history"""
    try:
        predictions = await db.predictions.find(
            {}, 
            {"_id": 0}
        ).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
        
        # Parse datetime strings back to datetime objects
        for pred in predictions:
            if isinstance(pred.get('created_at'), str):
                pred['created_at'] = datetime.fromisoformat(pred['created_at'].replace('Z', '+00:00'))
        
        return predictions
    except Exception as e:
        logger.error(f"Error fetching predictions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/predictions/{prediction_id}", response_model=PredictionResult)
async def get_prediction(prediction_id: str):
    """Get a specific prediction by ID"""
    try:
        prediction = await db.predictions.find_one(
            {"id": prediction_id},
            {"_id": 0}
        )
        
        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")
        
        if isinstance(prediction.get('created_at'), str):
            prediction['created_at'] = datetime.fromisoformat(prediction['created_at'].replace('Z', '+00:00'))
        
        return prediction
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.delete("/predictions/{prediction_id}")
async def delete_prediction(prediction_id: str):
    """Delete a prediction by ID"""
    try:
        result = await db.predictions.delete_one({"id": prediction_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Prediction not found")
        
        return {"message": "Prediction deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/metrics", response_model=AllModelMetrics)
async def get_model_metrics():
    """Get performance metrics of all trained models"""
    try:
        metrics = predictor.get_model_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error fetching metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        # Get total counts
        total_reviews = await db.predictions.count_documents({})
        fake_count = await db.predictions.count_documents({"is_fake": True})
        genuine_count = await db.predictions.count_documents({"is_fake": False})
        
        # Calculate percentages
        fake_percentage = (fake_count / total_reviews * 100) if total_reviews > 0 else 0
        genuine_percentage = (genuine_count / total_reviews * 100) if total_reviews > 0 else 0
        
        # Get average confidence
        pipeline = [
            {"$group": {"_id": None, "avg_confidence": {"$avg": "$confidence"}}}
        ]
        avg_result = await db.predictions.aggregate(pipeline).to_list(1)
        avg_confidence = avg_result[0]["avg_confidence"] if avg_result else 0
        
        # Get recent predictions
        recent = await db.predictions.find(
            {},
            {"_id": 0, "id": 1, "prediction": 1, "confidence": 1, "created_at": 1}
        ).sort("created_at", -1).limit(5).to_list(5)
        
        # Format recent predictions
        for pred in recent:
            if isinstance(pred.get('created_at'), str):
                pred['created_at'] = pred['created_at']
            elif hasattr(pred.get('created_at'), 'isoformat'):
                pred['created_at'] = pred['created_at'].isoformat()
        
        return DashboardStats(
            total_reviews=total_reviews,
            fake_count=fake_count,
            genuine_count=genuine_count,
            fake_percentage=round(fake_percentage, 2),
            genuine_percentage=round(genuine_percentage, 2),
            average_confidence=round(avg_confidence, 2) if avg_confidence else 0,
            recent_predictions=recent
        )
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/retrain")
async def retrain_models():
    """Retrain ML models"""
    try:
        result = predictor.retrain()
        return {
            "message": "Models retrained successfully",
            "details": result
        }
    except Exception as e:
        logger.error(f"Error retraining models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Include the router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("Fake Review Detection API starting up...")
    # Ensure predictor is initialized
    if not predictor.is_loaded:
        predictor._initialize()
    logger.info("ML models loaded and ready")


@app.on_event("shutdown")
async def shutdown_db_client():
    """Cleanup on shutdown"""
    client.close()
    logger.info("Database connection closed")
