"""Prescription API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Annotated, List
from datetime import datetime
import uuid
import os

from app.utils.database import get_db
from app.models import Prescription, User, Patient, Medicine, SyncStatus
from app.schemas import PrescriptionResponse
from app.security import get_current_user
from app.utils.config import settings
from app.utils.logging import get_logger
from app.services import ocr_service, medical_parser
from app.services.ocr_service import ocr_service

logger = get_logger(__name__)

router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])


@router.post("/upload", response_model=PrescriptionResponse, status_code=status.HTTP_201_CREATED)
async def upload_prescription(
    image: UploadFile = File(...),
    patient_id: int = Form(...),
    location_lat: float = Form(None),
    location_lng: float = Form(None),
    current_user: Annotated[User, Depends(get_current_user)] = None,
    db: Annotated[Session, Depends(get_db)] = None
):
    """Upload a prescription image with integrated model processing."""
    # Validate patient exists
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Validate file type
    file_ext = image.filename.split('.')[-1].lower()
    if file_ext not in ['jpg', 'jpeg', 'png', 'pdf']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only JPG, PNG, and PDF are allowed"
        )
    
    # Create uploads directory if it doesn't exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Generate unique filename
    file_uuid = str(uuid.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, f"{file_uuid}.{file_ext}")
    
    # Save file
    with open(file_path, "wb") as f:
        content = await image.read()
        f.write(content)
    
    # Process with all integrated models
    all_results = await ocr_service.extract_with_all_models(file_path)
    raw_ocr_text = all_results['final_text']
    
    # Parse prescription data if OCR was successful
    parsed_data = None
    needs_review = True  # Default to needs review
    
    if raw_ocr_text:
        parsed_data = ocr_service.parse_prescription(raw_ocr_text)
        # If we successfully parsed medicines, mark as not needing review
        if parsed_data.get('medicines') and len(parsed_data['medicines']) > 0:
            needs_review = False
        
        # Add model information to parsed data
        parsed_data['model_info'] = {
            'model_used': all_results['model_used'],
            'layoutlm_available': all_results['layoutlm'] is not None,
            'custom_model_available': all_results['custom_model'] is not None
        }
    
    # Create prescription record
    client_uuid = str(uuid.uuid4())
    new_prescription = Prescription(
        client_uuid=client_uuid,
        patient_id=patient_id,
        asha_worker_id=current_user.id,
        image_path=file_path,
        raw_ocr_text=raw_ocr_text,
        parsed_data=parsed_data,
        sync_status=SyncStatus.PENDING,
        needs_review=needs_review,
        location_lat=location_lat,
        location_lng=location_lng
    )
    
    db.add(new_prescription)
    db.commit()
    db.refresh(new_prescription)
    
    # Now add medicines if we have parsed data
    if parsed_data and parsed_data.get('medicines'):
        for med_data in parsed_data['medicines']:
            medicine = Medicine(
                prescription_id=new_prescription.id,
                name=med_data.get('name', 'Unknown'),
                dosage=med_data.get('dosage', 'N/A'),
                frequency=med_data.get('frequency', 'N/A'),
                duration=med_data.get('duration', 'N/A'),
                instructions=med_data.get('instructions'),
                created_at=datetime.utcnow()
            )
            db.add(medicine)
        
        db.commit()
        db.refresh(new_prescription)
        
        logger.info(f"Added {len(parsed_data['medicines'])} medicines to prescription {new_prescription.id}")
    db.refresh(new_prescription)
    
    logger.info(f"Prescription uploaded: {new_prescription.id} by user {current_user.username} using {all_results['model_used']}")
    
    return new_prescription


@router.get("/{prescription_id}", response_model=PrescriptionResponse)
async def get_prescription(
    prescription_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """Get prescription by ID."""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    
    if not prescription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prescription not found"
        )
    
    return prescription


@router.get("/", response_model=List[PrescriptionResponse])
async def list_prescriptions(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100
):
    """List all prescriptions."""
    query = db.query(Prescription)
    
    # Filter by user role
    if current_user.role.value == "ASHA_WORKER":
        query = query.filter(Prescription.asha_worker_id == current_user.id)
    elif current_user.role.value == "SUPERVISOR" and current_user.region:
        # Filter by region (simplified - would need join with user table)
        pass
    
    prescriptions = query.offset(skip).limit(limit).all()
    return prescriptions


@router.put("/{prescription_id}", response_model=PrescriptionResponse)
async def update_prescription(
    prescription_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """Update prescription."""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    
    if not prescription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prescription not found"
        )
    
    # Update logic here
    db.commit()
    db.refresh(prescription)
    
    return prescription


@router.delete("/{prescription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_prescription(
    prescription_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """Delete prescription."""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    
    if not prescription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prescription not found"
        )
    
    db.delete(prescription)
    db.commit()
    
    logger.info(f"Prescription deleted: {prescription_id}")
    
    return None
