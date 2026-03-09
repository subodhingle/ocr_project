"""Integrated pipeline that orchestrates all ML models together."""
import time
from typing import Dict, Any, Optional, List
from pathlib import Path

from app.utils.logging import get_logger
from app.services.ocr_service import ocr_service
from app.services.layoutlm_service import layoutlm_service
from app.services.handwriting_model import handwriting_model
from app.services.medical_parser import medical_parser
from app.services.visualization_service import visualization_service
from app.services.medicine_database import medicine_db

logger = get_logger(__name__)


class IntegratedPipeline:
    """
    Integrated pipeline that combines all models:
    1. Handwriting OCR Model (custom trained)
    2. LayoutLM (document understanding)
    3. Medical Parser (entity extraction)
    4. Medicine Database (validation)
    5. Visualization (detection display)
    """
    
    def __init__(self):
        self.use_custom_model = True
        self.use_layoutlm = True
        self.use_visualization = True
    
    async def process_prescription(
        self,
        image_path: str,
        patient_id: Optional[int] = None,
        use_all_models: bool = True
    ) -> Dict[str, Any]:
        """
        Process prescription through complete integrated pipeline.
        
        Args:
            image_path: Path to prescription image
            patient_id: Optional patient ID for context
            use_all_models: Whether to use all available models
            
        Returns:
            Comprehensive results from all models
        """
        start_time = time.time()
        logger.info(f"Starting integrated pipeline for {image_path}")
        
        results = {
            'success': False,
            'image_path': image_path,
            'patient_id': patient_id,
            'models_used': [],
            'ocr_results': {},
            'layoutlm_results': {},
            'parsed_data': {},
            'validated_medicines': [],
            'visualization': {},
            'processing_time': 0.0,
            'errors': []
        }
        
        try:
            # Step 1: Try LayoutLM for document understanding
            if use_all_models and self.use_layoutlm:
                logger.info("Step 1: Running LayoutLM document understanding...")
                try:
                    layoutlm_result = layoutlm_service.extract_prescription_data(image_path)
                    results['layoutlm_results'] = layoutlm_result
                    results['models_used'].append('LayoutLM')
                    
                    if layoutlm_result.get('success'):
                        logger.info("LayoutLM extraction successful")
                        # Extract text and bounding boxes for visualization
                        words, boxes = layoutlm_service.extract_text_with_boxes(image_path)
                        results['ocr_results']['words'] = words
                        results['ocr_results']['boxes'] = boxes
                except Exception as e:
                    logger.error(f"LayoutLM error: {e}")
                    results['errors'].append(f"LayoutLM: {str(e)}")
            
            # Step 2: Try custom handwriting model
            raw_text = None
            if use_all_models and self.use_custom_model and handwriting_model.model:
                logger.info("Step 2: Running custom handwriting OCR model...")
                try:
                    raw_text = handwriting_model.predict(image_path)
                    results['ocr_results']['custom_model_text'] = raw_text
                    results['models_used'].append('Custom Handwriting Model')
                    logger.info("Custom model prediction successful")
                except Exception as e:
                    logger.error(f"Custom model error: {e}")
                    results['errors'].append(f"Custom Model: {str(e)}")
            
            # Step 3: Fallback to standard OCR service
            if not raw_text:
                logger.info("Step 3: Running standard OCR extraction...")
                try:
                    raw_text = await ocr_service.extract_text(
                        image_path,
                        use_custom_model=False,
                        use_layoutlm=False
                    )
                    results['ocr_results']['standard_ocr_text'] = raw_text
                    results['models_used'].append('Standard OCR')
                except Exception as e:
                    logger.error(f"Standard OCR error: {e}")
                    results['errors'].append(f"Standard OCR: {str(e)}")
            
            # Use best available text
            final_text = raw_text
            if results['layoutlm_results'].get('raw_text'):
                final_text = results['layoutlm_results']['raw_text']
            
            results['ocr_results']['final_text'] = final_text
            
            if not final_text:
                raise ValueError("No text could be extracted from image")
            
            # Step 4: Parse medical entities
            logger.info("Step 4: Parsing medical entities...")
            try:
                parsed_data = medical_parser.parse_prescription(final_text)
                results['parsed_data'] = parsed_data
                results['models_used'].append('Medical Parser')
                logger.info(f"Parsed {len(parsed_data.get('medicines', []))} medicines")
            except Exception as e:
                logger.error(f"Medical parser error: {e}")
                results['errors'].append(f"Medical Parser: {str(e)}")
                parsed_data = {'medicines': [], 'patient_info': {}, 'doctor_info': {}}
            
            # Step 5: Validate medicines against database
            logger.info("Step 5: Validating medicines...")
            validated_medicines = []
            for medicine in parsed_data.get('medicines', []):
                try:
                    validation = medicine_db.validate_medicine_name(medicine.get('name', ''))
                    validated_medicine = {
                        **medicine,
                        'validation': validation,
                        'database_info': validation.get('medicine_info', {})
                    }
                    validated_medicines.append(validated_medicine)
                except Exception as e:
                    logger.error(f"Medicine validation error: {e}")
                    validated_medicines.append({
                        **medicine,
                        'validation': {'valid': False, 'error': str(e)}
                    })
            
            results['validated_medicines'] = validated_medicines
            results['models_used'].append('Medicine Database')
            logger.info(f"Validated {len(validated_medicines)} medicines")
            
            # Step 6: Generate visualizations
            if use_all_models and self.use_visualization:
                logger.info("Step 6: Generating visualizations...")
                try:
                    words = results['ocr_results'].get('words', [])
                    boxes = results['ocr_results'].get('boxes', [])
                    
                    if words and boxes:
                        # Generate detection visualization
                        detection_viz = visualization_service.visualize_ocr_detection(
                            image_path, words, boxes
                        )
                        results['visualization']['detection'] = detection_viz
                        
                        # Generate preprocessing steps
                        preprocessing = visualization_service.visualize_preprocessing_steps(
                            image_path
                        )
                        results['visualization']['preprocessing'] = preprocessing
                        
                        # Generate comprehensive report
                        report = visualization_service.create_detection_report(
                            image_path=image_path,
                            words=words,
                            boxes=boxes,
                            extracted_text=final_text,
                            processing_time=time.time() - start_time
                        )
                        results['visualization']['report'] = report
                        
                        results['models_used'].append('Visualization Service')
                        logger.info("Visualizations generated successfully")
                except Exception as e:
                    logger.error(f"Visualization error: {e}")
                    results['errors'].append(f"Visualization: {str(e)}")
            
            # Calculate final metrics
            results['processing_time'] = time.time() - start_time
            results['success'] = True
            results['needs_review'] = parsed_data.get('needs_review', True)
            
            # Summary statistics
            results['summary'] = {
                'total_medicines': len(validated_medicines),
                'validated_medicines': sum(1 for m in validated_medicines if m.get('validation', {}).get('valid')),
                'models_used_count': len(results['models_used']),
                'has_patient_info': bool(parsed_data.get('patient_info')),
                'has_doctor_info': bool(parsed_data.get('doctor_info')),
                'processing_time_seconds': round(results['processing_time'], 2)
            }
            
            logger.info(f"Pipeline completed successfully in {results['processing_time']:.2f}s")
            logger.info(f"Models used: {', '.join(results['models_used'])}")
            
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            results['success'] = False
            results['errors'].append(f"Pipeline: {str(e)}")
            results['processing_time'] = time.time() - start_time
        
        return results
    
    def get_model_status(self) -> Dict[str, Any]:
        """
        Get status of all models in the pipeline.
        
        Returns:
            Dictionary with model availability and status
        """
        status = {
            'custom_handwriting_model': {
                'available': handwriting_model.model is not None,
                'model_path': handwriting_model.model_path,
                'vocabulary_size': len(handwriting_model.char_to_idx)
            },
            'layoutlm': {
                'available': layoutlm_service.model is not None,
                'model_name': layoutlm_service.model_name,
                'device': layoutlm_service.device
            },
            'medical_parser': {
                'available': True,
                'frequency_patterns': len(medical_parser.FREQUENCY_MAP),
                'dosage_patterns': len(medical_parser.DOSAGE_PATTERNS)
            },
            'medicine_database': {
                'available': medicine_db.df is not None,
                'total_medicines': len(medicine_db.df) if medicine_db.df is not None else 0
            },
            'visualization': {
                'available': True,
                'color_schemes': len(visualization_service.colors)
            }
        }
        
        return status
    
    async def batch_process(
        self,
        image_paths: List[str],
        patient_ids: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Process multiple prescriptions in batch.
        
        Args:
            image_paths: List of image paths
            patient_ids: Optional list of patient IDs
            
        Returns:
            List of results for each prescription
        """
        results = []
        
        for idx, image_path in enumerate(image_paths):
            patient_id = patient_ids[idx] if patient_ids and idx < len(patient_ids) else None
            
            logger.info(f"Processing batch item {idx + 1}/{len(image_paths)}")
            result = await self.process_prescription(image_path, patient_id)
            results.append(result)
        
        logger.info(f"Batch processing completed: {len(results)} prescriptions")
        
        return results
    
    def compare_models(self, image_path: str) -> Dict[str, Any]:
        """
        Compare results from different models on the same image.
        
        Args:
            image_path: Path to prescription image
            
        Returns:
            Comparison results from all models
        """
        comparison = {
            'image_path': image_path,
            'models': {}
        }
        
        # Try custom model
        if handwriting_model.model:
            try:
                start = time.time()
                text = handwriting_model.predict(image_path)
                comparison['models']['custom_handwriting'] = {
                    'text': text,
                    'time': time.time() - start,
                    'success': True
                }
            except Exception as e:
                comparison['models']['custom_handwriting'] = {
                    'error': str(e),
                    'success': False
                }
        
        # Try LayoutLM
        if layoutlm_service.model:
            try:
                start = time.time()
                result = layoutlm_service.extract_prescription_data(image_path)
                comparison['models']['layoutlm'] = {
                    'text': result.get('raw_text'),
                    'extracted_data': result.get('extracted_data'),
                    'time': time.time() - start,
                    'success': result.get('success')
                }
            except Exception as e:
                comparison['models']['layoutlm'] = {
                    'error': str(e),
                    'success': False
                }
        
        return comparison


# Singleton instance
integrated_pipeline = IntegratedPipeline()
