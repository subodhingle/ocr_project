"""LayoutLM API endpoints for advanced document understanding."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import Annotated
from pydantic import BaseModel
import uuid
import os

from app.utils.database import get_db
from app.models import User
from app.security import get_current_user
from app.services.layoutlm_service import layoutlm_service
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/layoutlm", tags=["LayoutLM"])


class QuestionRequest(BaseModel):
    """Request for document question answering."""
    image_path: str
    question: str


class QuestionResponse(BaseModel):
    """Response for document question answering."""
    success: bool
    question: str
    answer: str
    error: str = None


class ExtractionResponse(BaseModel):
    """Response for prescription data extraction."""
    success: bool
    raw_text: str = None
    extracted_data: dict = None
    word_count: int = 0
    error: str = None


@router.post("/extract", response_model=ExtractionResponse)
async def extract_prescription(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    image: UploadFile = File(...)
):
    """
    Extract structured prescription data using LayoutLM.
    This provides more accurate extraction than basic OCR.
    """
    try:
        # Save uploaded image temporarily
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_extension = os.path.splitext(image.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # Save file
        with open(file_path, "wb") as f:
            content = await image.read()
            f.write(content)
        
        # Extract data using LayoutLM
        result = layoutlm_service.extract_prescription_data(file_path)
        
        if result['success']:
            return ExtractionResponse(
                success=True,
                raw_text=result['raw_text'],
                extracted_data=result['extracted_data'],
                word_count=result['word_count']
            )
        else:
            return ExtractionResponse(
                success=False,
                error=result.get('error', 'Unknown error')
            )
            
    except Exception as e:
        logger.error(f"LayoutLM extraction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Extraction failed: {str(e)}"
        )


@router.post("/question", response_model=QuestionResponse)
async def answer_question(
    request: QuestionRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """
    Answer a specific question about a prescription image.
    Uses LayoutLM's document understanding capabilities.
    """
    try:
        # Extract text and boxes
        words, boxes = layoutlm_service.extract_text_with_boxes(request.image_path)
        
        if not words:
            return QuestionResponse(
                success=False,
                question=request.question,
                answer="",
                error="No text found in image"
            )
        
        # Answer question
        answer = layoutlm_service.answer_question(
            request.question,
            words,
            boxes
        )
        
        return QuestionResponse(
            success=True,
            question=request.question,
            answer=answer
        )
        
    except Exception as e:
        logger.error(f"Question answering error: {e}")
        return QuestionResponse(
            success=False,
            question=request.question,
            answer="",
            error=str(e)
        )


@router.post("/medicines", response_model=dict)
async def extract_medicines(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    image: UploadFile = File(...)
):
    """
    Extract list of medicines from prescription using LayoutLM.
    Returns structured medicine data with dosage, frequency, and duration.
    """
    try:
        # Save uploaded image temporarily
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_extension = os.path.splitext(image.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # Save file
        with open(file_path, "wb") as f:
            content = await image.read()
            f.write(content)
        
        # Extract medicines
        medicines = layoutlm_service.extract_medicines_list(file_path)
        
        return {
            'success': True,
            'medicines': medicines,
            'count': len(medicines)
        }
        
    except Exception as e:
        logger.error(f"Medicine extraction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Medicine extraction failed: {str(e)}"
        )


@router.get("/status")
async def get_status(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """Check if LayoutLM model is loaded and ready."""
    is_loaded = layoutlm_service.model is not None
    
    return {
        'model_loaded': is_loaded,
        'model_name': layoutlm_service.model_name,
        'device': layoutlm_service.device,
        'status': 'ready' if is_loaded else 'not loaded'
    }
