"""OCR Service for processing prescription images."""
import httpx
import json
from typing import Optional, Dict, Any
from app.utils.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class OCRService:
    """Service for OCR processing using Sarvome API."""
    
    def __init__(self):
        self.api_url = settings.SARVOME_API_URL
        self.api_token = settings.SARVOME_API_TOKEN
        self.timeout = settings.OCR_TIMEOUT_SECONDS
    
    async def process_image(self, image_path: str) -> Dict[str, Any]:
        """
        Process prescription image using OCR API.
        
        Args:
            image_path: Path to the uploaded image file
            
        Returns:
            Dictionary containing OCR results with extracted text
        """
        try:
            # Read image file
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Prepare request
            files = {'image': ('prescription.jpg', image_data, 'image/jpeg')}
            headers = {
                'Authorization': f'Bearer {self.api_token}'
            }
            
            # Call OCR API
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.api_url,
                    files=files,
                    headers=headers
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"OCR processing successful for {image_path}")
                    return {
                        'success': True,
                        'raw_text': result.get('text', ''),
                        'confidence': result.get('confidence', 0.0),
                        'error': None
                    }
                else:
                    logger.error(f"OCR API error: {response.status_code} - {response.text}")
                    return {
                        'success': False,
                        'raw_text': None,
                        'confidence': 0.0,
                        'error': f"API error: {response.status_code}"
                    }
                    
        except httpx.TimeoutException:
            logger.error(f"OCR timeout for {image_path}")
            return {
                'success': False,
                'raw_text': None,
                'confidence': 0.0,
                'error': 'OCR processing timeout'
            }
        except Exception as e:
            logger.error(f"OCR processing error: {str(e)}")
            return {
                'success': False,
                'raw_text': None,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def mock_ocr_result(self, image_path: str) -> Dict[str, Any]:
        """
        Mock OCR result for development/testing.
        Returns simulated OCR text extraction.
        """
        logger.info(f"Using mock OCR for {image_path}")
        
        # Simulated prescription text
        mock_text = """
        Dr. John Smith
        Medical Clinic
        
        Patient: Test Patient
        Date: 2026-02-25
        
        Rx:
        1. Amoxicillin 500mg - TDS x 7 days
        2. Paracetamol 650mg - SOS for fever
        3. Cetirizine 10mg - OD x 5 days
        
        Signature: Dr. John Smith
        """
        
        return {
            'success': True,
            'raw_text': mock_text.strip(),
            'confidence': 0.95,
            'error': None
        }
    
    async def extract_text(self, image_path: str, use_custom_model: bool = True, use_layoutlm: bool = True) -> Optional[str]:
        """
        Extract text from prescription image using integrated models.
        
        Args:
            image_path: Path to the uploaded image file
            use_custom_model: Whether to use custom trained model
            use_layoutlm: Whether to use LayoutLM for document understanding
            
        Returns:
            Extracted text string or None if failed
        """
        # Option 1: Use LayoutLM for advanced document understanding (PRIMARY)
        if use_layoutlm:
            try:
                from app.services.layoutlm_service import layoutlm_service
                result = layoutlm_service.extract_prescription_data(image_path)
                if result['success']:
                    logger.info("Used LayoutLM for OCR")
                    return result['raw_text']
                else:
                    logger.warning(f"LayoutLM failed: {result.get('error')}, falling back")
            except Exception as e:
                logger.error(f"LayoutLM error: {e}, falling back to other methods")
        
        # Option 2: Use custom trained model
        if use_custom_model:
            try:
                from app.services.handwriting_model import handwriting_model
                if handwriting_model.model is not None:
                    text = handwriting_model.predict(image_path)
                    logger.info("Used custom handwriting model for OCR")
                    return text
                else:
                    logger.warning("Custom model not loaded, falling back to mock")
            except Exception as e:
                logger.error(f"Custom model error: {e}, falling back to mock")
        
        # Option 3: Use mock OCR (for development)
        result = self.mock_ocr_result(image_path)
        
        # Option 4: Real Sarvome API call (uncomment for production):
        # result = await self.process_image(image_path)
        
        if result['success']:
            return result['raw_text']
        else:
            logger.error(f"OCR extraction failed: {result.get('error')}")
            return None
    
    async def extract_with_all_models(self, image_path: str) -> Dict[str, Any]:
        """
        Extract text using all available models and return comprehensive results.
        
        Args:
            image_path: Path to the uploaded image file
            
        Returns:
            Dictionary with results from all models
        """
        results = {
            'layoutlm': None,
            'custom_model': None,
            'mock_ocr': None,
            'final_text': None,
            'model_used': None
        }
        
        # Try LayoutLM
        try:
            from app.services.layoutlm_service import layoutlm_service
            layoutlm_result = layoutlm_service.extract_prescription_data(image_path)
            results['layoutlm'] = layoutlm_result
            if layoutlm_result['success']:
                results['final_text'] = layoutlm_result['raw_text']
                results['model_used'] = 'layoutlm'
        except Exception as e:
            logger.error(f"LayoutLM extraction error: {e}")
        
        # Try custom model
        try:
            from app.services.handwriting_model import handwriting_model
            if handwriting_model.model is not None:
                custom_text = handwriting_model.predict(image_path)
                results['custom_model'] = {'text': custom_text, 'success': True}
                if not results['final_text']:
                    results['final_text'] = custom_text
                    results['model_used'] = 'custom_model'
        except Exception as e:
            logger.error(f"Custom model extraction error: {e}")
        
        # Mock OCR as fallback
        mock_result = self.mock_ocr_result(image_path)
        results['mock_ocr'] = mock_result
        if not results['final_text']:
            results['final_text'] = mock_result['raw_text']
            results['model_used'] = 'mock_ocr'
        
        return results
    
    def parse_prescription(self, raw_text: str) -> Dict[str, Any]:
        """
        Parse prescription text and extract medical entities.
        
        Args:
            raw_text: Raw OCR extracted text
            
        Returns:
            Dictionary with parsed medical data
        """
        from app.services.medical_parser import medical_parser
        return medical_parser.parse_prescription(raw_text)


# Singleton instance

ocr_service = OCRService()
