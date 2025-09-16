"""
Main FastAPI Application for Smart Tourist Safety Monitoring System
AI Engine with modular microservices
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from datetime import datetime
from typing import Dict, Any

# Import API routers
from api.scoring import router as scoring_router
from api.anomaly import router as anomaly_router
from api.heatmap import router as heatmap_router
from api.train import router as train_router
from api.fir_generator import router as fir_router


app = FastAPI(
    title="Smart Tourist Safety Monitoring System - AI Engine",
   
    version="1.0.0",
    contact={
        "name": "429_BeginCoding",
        
    },
    license_info={
        "name": "IIIT Bhopal",
    },
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:8080",  # Vue dev server
        "https://your-frontend-domain.com",  # Production frontend
        "capacitor://localhost",  # Capacitor mobile apps
        "ionic://localhost",      # Ionic mobile apps
        "http://localhost",       # Local development
        "https://localhost",      # Local HTTPS
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


app.include_router(scoring_router, prefix="/api/v1", tags=["Safety Scoring"])
app.include_router(anomaly_router, prefix="/api/v1", tags=["Anomaly Detection"])
app.include_router(heatmap_router, prefix="/api/v1", tags=["Risk Heatmaps"])
app.include_router(train_router, prefix="/api/v1", tags=["Model Training"])
app.include_router(fir_router, prefix="/fir", tags=["FIR Generator"])

@app.get("/", response_model=Dict[str, Any])
async def root():
    """Root endpoint with system information"""
    return {
        "message": "Smart Tourist Safety Monitoring System - AI Engine",
        "version": "1.0.0",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "safety_score": "/api/v1/safety-score",
            "anomaly_detection": "/api/v1/detect-anomalies",
            "risk_heatmap": "/api/v1/risk-heatmap",
            "model_training": "/api/v1/train-model",
            "fir_generator": "/fir/generate-fir",
            "documentation": "/docs",
            "health": "/health"
        },
        "coverage_area": [
            "Arunachal Pradesh",
            "Assam", 
            "Manipur",
            "Meghalaya",
            "Mizoram",
            "Nagaland",
            "Sikkim",
            "Tripura"
        ]
    }

@app.get("/health", response_model=Dict[str, Any])
async def health_check():
    """Comprehensive health check endpoint"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "components": {}
    }
    
  
    model_path = "models/safety_model.pkl"
    health_status["components"]["ml_model"] = {
        "status": "available" if os.path.exists(model_path) else "not_found",
        "path": model_path
    }
    
    data_path = "data/ne_synthetic_data.csv"
    health_status["components"]["training_data"] = {
        "status": "available" if os.path.exists(data_path) else "not_found",
        "path": data_path
    }
    
    
    health_status["components"]["api_endpoints"] = {
        "safety_scoring": "operational",
        "anomaly_detection": "operational", 
        "risk_heatmaps": "operational",
        "model_training": "operational",
        "fir_generator": "operational"
    }
    
    return health_status

@app.get("/api/v1/status", response_model=Dict[str, Any])
async def api_status():
    """API status endpoint"""
    return {
        "api_version": "v1",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "available_endpoints": {
            "safety_score": {
                "method": "POST",
                "path": "/api/v1/safety-score",
                "description": "Calculate hybrid safety score for tourist"
            },
            "anomaly_detection": {
                "method": "POST", 
                "path": "/api/v1/detect-anomalies",
                "description": "Detect anomalies in tourist behavior"
            },
            "risk_heatmap": {
                "method": "GET/POST",
                "path": "/api/v1/risk-heatmap",
                "description": "Generate risk heatmap as GeoJSON"
            },
            "model_training": {
                "method": "POST",
                "path": "/api/v1/train-model",
                "description": "Retrain ML model on new data"
            },
            "fir_generator": {
                "method": "POST",
                "path": "/fir/generate-fir",
                "description": "Generate automated E-FIR draft for incidents"
            }
        }
    }

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Endpoint not found",
            "message": "The requested endpoint does not exist",
            "available_endpoints": [
                "/api/v1/safety-score",
                "/api/v1/detect-anomalies", 
                "/api/v1/risk-heatmap",
                "/api/v1/train-model",
                "/fir/generate-fir",
                "/docs",
                "/health"
            ],
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

if __name__ == "__main__":
    import os
    
    # Production configuration
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0")
    debug = os.environ.get("DEBUG", "false").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )



