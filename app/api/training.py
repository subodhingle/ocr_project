"""Training API endpoints for handwriting OCR model."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from pydantic import BaseModel

from app.utils.database import get_db
from app.models import User
from app.security import get_current_user
from app.services.training_service import training_service
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/training", tags=["Training"])


class TrainingSample(BaseModel):
    """Training sample data."""
    image_path: str
    corrected_text: str
    prescription_id: Optional[int] = None


class TrainingRequest(BaseModel):
    """Training request parameters."""
    epochs: int = 50
    batch_size: int = 16
    train_split: float = 0.8


class TrainingResponse(BaseModel):
    """Training response."""
    success: bool
    message: str
    stats: dict


@router.post("/add-sample", response_model=TrainingResponse)
async def add_training_sample(
    sample: TrainingSample,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """
    Add a training sample with human-corrected text.
    This allows the system to learn from corrections.
    """
    success = training_service.add_training_sample(
        image_path=sample.image_path,
        corrected_text=sample.corrected_text,
        prescription_id=sample.prescription_id
    )
    
    if success:
        stats = training_service.get_training_stats()
        return TrainingResponse(
            success=True,
            message="Training sample added successfully",
            stats=stats
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add training sample"
        )


@router.post("/collect-from-db", response_model=TrainingResponse)
async def collect_training_data(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    min_confidence: float = 0.8
):
    """
    Collect training data from verified prescriptions in database.
    Only collects prescriptions that have been reviewed and verified.
    """
    count = training_service.collect_from_database(min_confidence)
    stats = training_service.get_training_stats()
    
    return TrainingResponse(
        success=True,
        message=f"Collected {count} training samples from database",
        stats=stats
    )


@router.post("/train", response_model=TrainingResponse)
async def train_model(
    request: TrainingRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """
    Train the handwriting OCR model with collected data.
    This is a long-running operation that trains a neural network.
    """
    try:
        results = training_service.train_model(
            epochs=request.epochs,
            batch_size=request.batch_size,
            train_split=request.train_split
        )
        
        return TrainingResponse(
            success=True,
            message=f"Model trained successfully with {results['train_samples']} samples",
            stats=results
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Training error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Training failed: {str(e)}"
        )


@router.get("/stats", response_model=TrainingResponse)
async def get_training_stats(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """Get statistics about training data and model."""
    stats = training_service.get_training_stats()
    
    return TrainingResponse(
        success=True,
        message="Training statistics retrieved",
        stats=stats
    )


@router.post("/upload-training-image")
async def upload_training_image(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    image: UploadFile = File(...),
    corrected_text: str = Form(...)
):
    """
    Upload a prescription image with corrected text for training.
    This allows manual addition of training samples.
    """
    import uuid
    import os
    
    # Save uploaded image
    training_dir = "training_data/images"
    os.makedirs(training_dir, exist_ok=True)
    
    file_extension = os.path.splitext(image.filename)[1]
    filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(training_dir, filename)
    
    # Save file
    with open(file_path, "wb") as f:
        content = await image.read()
        f.write(content)
    
    # Add to training data
    success = training_service.add_training_sample(
        image_path=file_path,
        corrected_text=corrected_text
    )
    
    if success:
        stats = training_service.get_training_stats()
        return TrainingResponse(
            success=True,
            message="Training image uploaded successfully",
            stats=stats
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add training image"
        )
