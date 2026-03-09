"""Visualization API endpoints for real-time model visualization."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import Annotated, Dict, Any
import os
import uuid
import time

from app.utils.database import get_db
from app.models import User
from app.security import get_current_user
from app.utils.config import settings
from app.utils.logging import get_logger
from app.services.ocr_service import ocr_service
from app.services.layoutlm_service import layoutlm_service
from app.services.visualization_service import visualization_service

logger = get_logger(__name__)

router = APIRouter(prefix="/visualization", tags=["Visualization"])


@router.post("/analyze", response_model=Dict[str, Any])
async def analyze_prescription_with_visualization(
    image: UploadFile = File(...),
    current_user: Annotated[User, Depends(get_current_user)] = None,
    db: Annotated[Session, Depends(get_db)] = None
):
    """
    Analyze prescription with real-time visualization of all models.
    
    Returns comprehensive analysis with visualizations showing:
    - LayoutLM document understanding
    - OCR word detection with bounding boxes
    - Preprocessing steps
    - Extracted structured data
    """
    start_time = time.time()
    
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
    
    try:
        # Extract with all models
        all_results = await ocr_service.extract_with_all_models(file_path)
        
        # Get LayoutLM detailed results
        layoutlm_result = all_results.get('layoutlm')
        words = []
        boxes = []
        
        if layoutlm_result and layoutlm_result.get('success'):
            words, boxes = layoutlm_service.extract_text_with_boxes(file_path)
        
        # Create visualizations
        visualizations = {}
        
        # 1. LayoutLM extraction visualization
        if layoutlm_result and layoutlm_result.get('success'):
            layoutlm_viz = visualization_service.visualize_layoutlm_extraction(
                file_path,
                words,
                boxes,
                layoutlm_result.get('extracted_data', {})
            )
            visualizations['layoutlm_extraction'] = layoutlm_viz
        
        # 2. OCR detection with bounding boxes
        if words and boxes:
            ocr_viz = visualization_service.visualize_ocr_detection(
                file_path,
                words,
                boxes
            )
            visualizations['ocr_detection'] = ocr_viz
        
        # 3. Preprocessing steps
        preprocessing_viz = visualization_service.visualize_preprocessing_steps(file_path)
        visualizations['preprocessing'] = preprocessing_viz
        
        # 4. Character segmentation
        char_seg_viz = visualization_service.visualize_character_segmentation(file_path)
        visualizations['character_segmentation'] = char_seg_viz
        
        # 5. Model comparison
        comparison_viz = visualization_service.create_model_comparison_visualization(
            file_path,
            layoutlm_result,
            all_results.get('custom_model'),
            all_results.get('mock_ocr')
        )
        visualizations.update(comparison_viz)
        
        # Parse medical data
        parsed_data = None
        if all_results['final_text']:
            parsed_data = ocr_service.parse_prescription(all_results['final_text'])
        
        processing_time = time.time() - start_time
        
        # Create comprehensive report
        report = visualization_service.create_detection_report(
            file_path,
            words,
            boxes,
            extracted_text=all_results['final_text'],
            processing_time=processing_time
        )
        
        response = {
            'success': True,
            'processing_time': processing_time,
            'model_used': all_results['model_used'],
            'models_results': {
                'layoutlm': layoutlm_result,
                'custom_model': all_results.get('custom_model'),
                'mock_ocr': all_results.get('mock_ocr')
            },
            'extracted_text': all_results['final_text'],
            'parsed_data': parsed_data,
            'visualizations': visualizations,
            'report': report,
            'statistics': {
                'total_words': len(words),
                'layoutlm_available': layoutlm_result is not None and layoutlm_result.get('success', False),
                'custom_model_available': all_results.get('custom_model') is not None
            }
        }
        
        logger.info(f"Prescription analyzed with visualization in {processing_time:.2f}s")
        
        return response
        
    except Exception as e:
        logger.error(f"Visualization analysis error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/layoutlm-demo", response_model=Dict[str, Any])
async def layoutlm_demo(
    image: UploadFile = File(...),
    current_user: Annotated[User, Depends(get_current_user)] = None
):
    """
    Demo endpoint specifically for LayoutLM visualization.
    Shows real-time document understanding with labeled regions.
    """
    start_time = time.time()
    
    # Validate file type
    file_ext = image.filename.split('.')[-1].lower()
    if file_ext not in ['jpg', 'jpeg', 'png', 'pdf']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only JPG, PNG, and PDF are allowed"
        )
    
    # Create uploads directory
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Save file
    file_uuid = str(uuid.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, f"{file_uuid}.{file_ext}")
    
    with open(file_path, "wb") as f:
        content = await image.read()
        f.write(content)
    
    try:
        # Extract with LayoutLM
        layoutlm_result = layoutlm_service.extract_prescription_data(file_path)
        
        if not layoutlm_result.get('success'):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="LayoutLM extraction failed"
            )
        
        # Get words and boxes
        words, boxes = layoutlm_service.extract_text_with_boxes(file_path)
        
        # Create visualization
        layoutlm_viz = visualization_service.visualize_layoutlm_extraction(
            file_path,
            words,
            boxes,
            layoutlm_result.get('extracted_data', {})
        )
        
        # Create OCR detection visualization
        ocr_viz = visualization_service.visualize_ocr_detection(
            file_path,
            words,
            boxes
        )
        
        processing_time = time.time() - start_time
        
        response = {
            'success': True,
            'processing_time': processing_time,
            'extracted_data': layoutlm_result.get('extracted_data', {}),
            'raw_text': layoutlm_result.get('raw_text', ''),
            'word_count': len(words),
            'visualizations': {
                'layoutlm_labeled': layoutlm_viz,
                'ocr_detection': ocr_viz
            }
        }
        
        logger.info(f"LayoutLM demo completed in {processing_time:.2f}s")
        
        return response
        
    except Exception as e:
        logger.error(f"LayoutLM demo error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"LayoutLM demo failed: {str(e)}"
        )
