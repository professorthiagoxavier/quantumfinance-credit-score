"""
Main API module for Credit Score Classification.
Provides endpoints for model prediction, health checks, and model management.
"""

from fastapi import FastAPI, HTTPException, Depends, status, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
import joblib
import json
import yaml
import os
import logging
from datetime import datetime, timedelta
import sys

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from .auth import (
    get_current_user, 
    require_admin_role, 
    require_partner_role,
    check_rate_limit_dependency,
    authenticate_user,
    auth_manager,
    User
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="QuantumFinance Credit Score API",
    description="API for credit score classification using machine learning models",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class CreditScoreRequest(BaseModel):
    """Request model for credit score prediction."""
    Age: int = Field(..., ge=18, le=100, description="Age of the customer")
    Annual_Income: float = Field(..., ge=0, description="Annual income")
    Monthly_Inhand_Salary: float = Field(..., ge=0, description="Monthly in-hand salary")
    Num_Bank_Accounts: int = Field(..., ge=0, description="Number of bank accounts")
    Num_Credit_Card: int = Field(..., ge=0, description="Number of credit cards")
    Interest_Rate: float = Field(..., ge=0, le=100, description="Interest rate")
    Num_of_Loan: int = Field(..., ge=0, description="Number of loans")
    Delay_from_due_date: int = Field(..., ge=0, description="Delay from due date")
    Num_of_Delayed_Payment: int = Field(..., ge=0, description="Number of delayed payments")
    Changed_Credit_Limit: float = Field(..., description="Changed credit limit")
    Num_Credit_Inquiries: int = Field(..., ge=0, description="Number of credit inquiries")
    Outstanding_Debt: float = Field(..., ge=0, description="Outstanding debt")
    Credit_Utilization_Ratio: float = Field(..., ge=0, le=100, description="Credit utilization ratio")
    Total_EMI_per_month: float = Field(..., ge=0, description="Total EMI per month")
    Amount_invested_monthly: float = Field(..., ge=0, description="Amount invested monthly")
    Monthly_Balance: float = Field(..., description="Monthly balance")
    Occupation: str = Field(..., description="Occupation")
    Credit_Mix: str = Field(..., description="Credit mix")
    Payment_of_Min_Amount: str = Field(..., description="Payment of minimum amount")
    Payment_Behaviour: str = Field(..., description="Payment behaviour")
    Credit_History_Age: str = Field(..., description="Credit history age")

class CreditScoreResponse(BaseModel):
    """Response model for credit score prediction."""
    prediction: str = Field(..., description="Predicted credit score class")
    probability: Dict[str, float] = Field(..., description="Prediction probabilities for each class")
    confidence: float = Field(..., description="Confidence score")
    model_version: str = Field(..., description="Model version used")
    timestamp: str = Field(..., description="Prediction timestamp")

class UserLogin(BaseModel):
    """User login model."""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")

class Token(BaseModel):
    """Token response model."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(..., description="Token type")

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Service status")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    model_version: Optional[str] = Field(None, description="Current model version")
    timestamp: str = Field(..., description="Health check timestamp")

class ModelInfo(BaseModel):
    """Model information response model."""
    model_version: str = Field(..., description="Model version")
    model_type: str = Field(..., description="Model type")
    training_timestamp: str = Field(..., description="Training timestamp")
    feature_names: List[str] = Field(..., description="Feature names")
    target_classes: List[str] = Field(..., description="Target classes")
    performance_metrics: Dict[str, float] = Field(..., description="Performance metrics")


class CreditScorePredictor:
    """Credit score prediction service."""
    
    def __init__(self):
        """Initialize the predictor."""
        self.model = None
        self.preprocessing_info = None
        self.model_metadata = None
        self.load_latest_model()
    
    def load_latest_model(self):
        """Load the latest trained model."""
        try:
            models_dir = "models/"
            if not os.path.exists(models_dir):
                logger.warning("Models directory not found")
                return
            
            # Find the latest model
            model_files = [f for f in os.listdir(models_dir) if f.endswith('.joblib')]
            if not model_files:
                logger.warning("No trained models found")
                return
            
            latest_model = sorted(model_files)[-1]
            model_path = f"{models_dir}{latest_model}"
            preprocessing_path = f"{models_dir}{latest_model.replace('.joblib', '_preprocessing.json')}"
            metadata_path = f"{models_dir}{latest_model.replace('.joblib', '_metadata.json')}"
            
            # Load model
            self.model = joblib.load(model_path)
            
            # Load preprocessing info
            with open(preprocessing_path, 'r') as f:
                self.preprocessing_info = json.load(f)
            
            # Load metadata
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    self.model_metadata = json.load(f)
            
            logger.info(f"Loaded model: {latest_model}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
    
    def preprocess_input(self, request: CreditScoreRequest) -> pd.DataFrame:
        """Preprocess input data for prediction."""
        # Convert request to DataFrame
        input_data = pd.DataFrame([request.dict()])
        
        # Apply preprocessing steps
        # 1. Handle categorical features
        categorical_cols = self.preprocessing_info['label_encoders'].keys()
        for col in categorical_cols:
            if col in input_data.columns:
                le = self.preprocessing_info['label_encoders'][col]
                # Find the mapping for the input value
                if request.dict()[col] in le:
                    input_data[col] = le.index(request.dict()[col])
                else:
                    # Use default value if not found
                    input_data[col] = 0
        
        # 2. Scale numerical features
        numerical_cols = [col for col in input_data.columns if col not in categorical_cols]
        scaler_params = self.preprocessing_info['scaler_params']
        
        if scaler_params['mean_'] and scaler_params['scale_']:
            for i, col in enumerate(numerical_cols):
                if i < len(scaler_params['mean_']):
                    input_data[col] = (input_data[col] - scaler_params['mean_'][i]) / scaler_params['scale_'][i]
        
        # Ensure correct feature order
        feature_names = self.preprocessing_info['feature_names']
        input_data = input_data[feature_names]
        
        return input_data
    
    def predict(self, request: CreditScoreRequest) -> CreditScoreResponse:
        """Make a credit score prediction."""
        if self.model is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Model not loaded"
            )
        
        try:
            # Preprocess input
            input_data = self.preprocess_input(request)
            
            # Make prediction
            prediction = self.model.predict(input_data)[0]
            probabilities = self.model.predict_proba(input_data)[0]
            
            # Convert prediction to class name
            target_classes = self.preprocessing_info['target_classes']
            predicted_class = target_classes[prediction]
            
            # Create probability dictionary
            prob_dict = {target_classes[i]: float(prob) for i, prob in enumerate(probabilities)}
            
            # Calculate confidence (max probability)
            confidence = float(max(probabilities))
            
            return CreditScoreResponse(
                prediction=predicted_class,
                probability=prob_dict,
                confidence=confidence,
                model_version=self.model_metadata.get('model_version', 'unknown') if self.model_metadata else 'unknown',
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Prediction failed: {str(e)}"
            )


# Initialize predictor
predictor = CreditScorePredictor()


# Authentication endpoints
@app.post("/auth/login", response_model=Token)
async def login(user_credentials: UserLogin):
    """Login endpoint to get access token."""
    user = authenticate_user(user_credentials.username, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth_manager.access_token_expire_minutes)
    access_token = auth_manager.create_access_token(
        data={"sub": user.username, "role": user.role}, 
        expires_delta=access_token_expires
    )
    
    logger.info(f"User {user.username} logged in successfully")
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/auth/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information."""
    return {
        "username": current_user.username,
        "role": current_user.role
    }


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        model_loaded=predictor.model is not None,
        model_version=predictor.model_metadata.get('model_version', None) if predictor.model_metadata else None,
        timestamp=datetime.now().isoformat()
    )


# Model information endpoint
@app.get("/model/info", response_model=ModelInfo)
async def get_model_info(current_user: User = Depends(require_partner_role)):
    """Get model information."""
    if predictor.model_metadata is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Model metadata not available"
        )
    
    return ModelInfo(
        model_version=predictor.model_metadata['model_version'],
        model_type=predictor.model_metadata['model_type'],
        training_timestamp=predictor.model_metadata['training_timestamp'],
        feature_names=predictor.preprocessing_info['feature_names'],
        target_classes=predictor.preprocessing_info['target_classes'],
        performance_metrics={}  # Could be loaded from evaluation results
    )


# Prediction endpoint
@app.post("/predict", response_model=CreditScoreResponse)
async def predict_credit_score(
    request: CreditScoreRequest,
    current_user: User = Depends(require_partner_role),
    rate_limit: bool = Depends(check_rate_limit_dependency)
):
    """Predict credit score for given customer data."""
    logger.info(f"Prediction request from user: {current_user.username}")
    
    result = predictor.predict(request)
    
    # Log prediction (in production, store in database)
    logger.info(f"Prediction made: {result.prediction} with confidence {result.confidence:.3f}")
    
    return result


# Batch prediction endpoint
@app.post("/predict/batch")
async def predict_credit_score_batch(
    requests: List[CreditScoreRequest],
    current_user: User = Depends(require_partner_role),
    rate_limit: bool = Depends(check_rate_limit_dependency)
):
    """Predict credit scores for multiple customers."""
    if len(requests) > 100:  # Limit batch size
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Batch size too large. Maximum 100 requests allowed."
        )
    
    logger.info(f"Batch prediction request from user: {current_user.username} for {len(requests)} records")
    
    results = []
    for request in requests:
        try:
            result = predictor.predict(request)
            results.append(result)
        except Exception as e:
            results.append({
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
    
    return {
        "predictions": results,
        "total_processed": len(requests),
        "successful_predictions": len([r for r in results if "error" not in r]),
        "timestamp": datetime.now().isoformat()
    }


# Admin endpoints
@app.post("/model/reload")
async def reload_model(current_user: User = Depends(require_admin_role)):
    """Reload the latest model (admin only)."""
    logger.info(f"Model reload requested by admin: {current_user.username}")
    
    try:
        predictor.load_latest_model()
        return {
            "message": "Model reloaded successfully",
            "model_version": predictor.model_metadata.get('model_version', 'unknown') if predictor.model_metadata else 'unknown',
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reload model: {str(e)}"
        )


@app.get("/admin/users")
async def list_users(current_user: User = Depends(require_admin_role)):
    """List all users (admin only)."""
    from auth import users_db
    
    users = []
    for username, user in users_db.items():
        users.append({
            "username": username,
            "role": user.role
        })
    
    return {"users": users}


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "QuantumFinance Credit Score API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 