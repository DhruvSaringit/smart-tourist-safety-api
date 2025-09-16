"""
Model Training API Endpoint
Retrain ML model on new data via FastAPI
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import os
import sys
import pandas as pd
from datetime import datetime
import asyncio

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from train import SafetyModelTrainer

router = APIRouter()

class TrainingRequest(BaseModel):
    """Request model for model training"""
    data_path: Optional[str] = Field(default="data/ne_synthetic_data.csv", description="Path to training data CSV")
    test_size: float = Field(default=0.2, ge=0.1, le=0.5, description="Test set size ratio")
    random_state: int = Field(default=42, description="Random state for reproducibility")
    n_estimators: int = Field(default=100, ge=10, le=500, description="Number of trees in RandomForest")
    max_depth: int = Field(default=15, ge=5, le=50, description="Maximum depth of trees")
    min_samples_split: int = Field(default=5, ge=2, le=20, description="Minimum samples to split")
    min_samples_leaf: int = Field(default=2, ge=1, le=10, description="Minimum samples per leaf")

class TrainingResponse(BaseModel):
    """Response model for training results"""
    status: str
    message: str
    training_id: str
    metrics: Optional[Dict[str, Any]] = None
    timestamp: str

class TrainingStatus(BaseModel):
    """Model for training status"""
    training_id: str
    status: str 
    progress: float = Field(ge=0, le=100)
    message: str
    metrics: Optional[Dict[str, Any]] = None
    start_time: str
    end_time: Optional[str] = None
    error: Optional[str] = None

class ModelTrainingService:
    """Service for managing model training"""
    
    def __init__(self):
        self.training_jobs = {}
        self.model_path = "models/"
    
    def generate_training_id(self) -> str:
        """Generate unique training ID"""
        return f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}"
    
    async def train_model_async(self, training_id: str, request: TrainingRequest):
        """Async model training function"""
        try:
            # Update status to training
            self.training_jobs[training_id].status = "training"
            self.training_jobs[training_id].progress = 10
            self.training_jobs[training_id].message = "Initializing trainer..."
            
          
            trainer = SafetyModelTrainer(
                data_path=request.data_path,
                model_path=self.model_path
            )
            
            
            self.training_jobs[training_id].progress = 20
            self.training_jobs[training_id].message = "Loading data..."
            
           
            trainer.load_data()
            
           
            self.training_jobs[training_id].progress = 40
            self.training_jobs[training_id].message = "Preparing features..."
            
           
            trainer.prepare_features()
            
           
            self.training_jobs[training_id].progress = 60
            self.training_jobs[training_id].message = "Training model..."
            
           
            trainer.model = None 
            trainer.train_model(
                test_size=request.test_size,
                random_state=request.random_state
            )
            
           
            self.training_jobs[training_id].progress = 80
            self.training_jobs[training_id].message = "Saving model..."
            
            
            trainer.save_model()
            
            self.training_jobs[training_id].progress = 100
            self.training_jobs[training_id].status = "completed"
            self.training_jobs[training_id].message = "Training completed successfully"
            self.training_jobs[training_id].end_time = datetime.now().isoformat()
            
            
            self.training_jobs[training_id].metrics = {
                "status": "completed",
                "model_saved": True,
                "data_path": request.data_path,
                "parameters": {
                    "test_size": request.test_size,
                    "random_state": request.random_state,
                    "n_estimators": request.n_estimators,
                    "max_depth": request.max_depth,
                    "min_samples_split": request.min_samples_split,
                    "min_samples_leaf": request.min_samples_leaf
                }
            }
            
        except Exception as e:
           
            self.training_jobs[training_id].status = "failed"
            self.training_jobs[training_id].message = f"Training failed: {str(e)}"
            self.training_jobs[training_id].error = str(e)
            self.training_jobs[training_id].end_time = datetime.now().isoformat()
            print(f"Training failed for {training_id}: {e}")
    
    def start_training(self, request: TrainingRequest) -> str:
        """Start model training job"""
        training_id = self.generate_training_id()
        
       
        self.training_jobs[training_id] = TrainingStatus(
            training_id=training_id,
            status="pending",
            progress=0,
            message="Training job queued",
            start_time=datetime.now().isoformat()
        )
        
       
        asyncio.create_task(self.train_model_async(training_id, request))
        
        return training_id
    
    def get_training_status(self, training_id: str) -> Optional[TrainingStatus]:
        """Get training status by ID"""
        return self.training_jobs.get(training_id)
    
    def list_training_jobs(self) -> Dict[str, TrainingStatus]:
        """List all training jobs"""
        return self.training_jobs


training_service = ModelTrainingService()

@router.post("/train-model", response_model=TrainingResponse)
async def train_model(request: TrainingRequest, background_tasks: BackgroundTasks):
    """
    Start model training with new data
    
    Returns training ID for status tracking
    """
    try:
       
        if not os.path.exists(request.data_path):
            raise HTTPException(
                status_code=400, 
                detail=f"Data file not found: {request.data_path}"
            )
        
      
        training_id = training_service.start_training(request)
        
        return TrainingResponse(
            status="started",
            message=f"Training started with ID: {training_id}",
            training_id=training_id,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting training: {str(e)}")

@router.get("/training-status/{training_id}", response_model=TrainingStatus)
async def get_training_status(training_id: str):
    """
    Get training status by ID
    
    Returns current status, progress, and metrics
    """
    status = training_service.get_training_status(training_id)
    if not status:
        raise HTTPException(status_code=404, detail=f"Training job not found: {training_id}")
    
    return status

@router.get("/training-jobs", response_model=Dict[str, TrainingStatus])
async def list_training_jobs():
    """
    List all training jobs
    
    Returns all training jobs with their status
    """
    return training_service.list_training_jobs()

@router.post("/train-model-sync", response_model=TrainingResponse)
async def train_model_sync(request: TrainingRequest):
    """
    Train model synchronously (for small datasets)
    
    Returns training results immediately
    """
    try:
      
        if not os.path.exists(request.data_path):
            raise HTTPException(
                status_code=400, 
                detail=f"Data file not found: {request.data_path}"
            )
        trainer = SafetyModelTrainer(
            data_path=request.data_path,
            model_path="models/"
        )
        
        
        trainer.load_data()
        trainer.prepare_features()
        
       
        metrics = trainer.train_model(
            test_size=request.test_size,    #train
            random_state=request.random_state
        )
        
     
        trainer.save_model()
        
        return TrainingResponse(
            status="completed",
            message="Model trained and saved successfully",
            training_id=f"sync_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            metrics=metrics,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training model: {str(e)}")

@router.get("/model-info")
async def get_model_info():
    """
    Get information about the current model
    
    Returns model metadata and performance metrics
    """
    try:
        model_path = "models/"
        
       
        model_file = os.path.join(model_path, "safety_model.pkl")
        metadata_file = os.path.join(model_path, "model_metadata.pkl")
        
        if not os.path.exists(model_file):
            return {
                "status": "no_model",
                "message": "No trained model found",
                "timestamp": datetime.now().isoformat()
            }
        
      
        import pickle
        with open(metadata_file, 'rb') as f:
            metadata = pickle.load(f)
        
       
        model_size = os.path.getsize(model_file)
        model_modified = datetime.fromtimestamp(os.path.getmtime(model_file))
        
        return {
            "status": "model_available",
            "model_info": {
                "model_type": metadata.get("model_type", "Unknown"),
                "feature_count": len(metadata.get("feature_columns", [])),
                "model_size_mb": round(model_size / (1024 * 1024), 2),
                "last_trained": model_modified.isoformat(),
                "parameters": {
                    "n_estimators": metadata.get("n_estimators", "Unknown"),
                    "max_depth": metadata.get("max_depth", "Unknown"),
                    "min_samples_split": metadata.get("min_samples_split", "Unknown"),
                    "min_samples_leaf": metadata.get("min_samples_leaf", "Unknown")
                }
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting model info: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service_initialized": True,
        "active_jobs": len(training_service.training_jobs),
        "timestamp": datetime.now().isoformat()
    }



