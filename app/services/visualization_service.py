"""Visualization service to show how models detect handwriting."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import io
import base64
from typing import Dict, List, Tuple, Optional, Any
import os

from app.utils.logging import get_logger
logger = get_logger(__name__)
class VisualizationService:
    """Service for visualizing handwriting detection process."""
    
    def __init__(self):
        self.colors = {
            'high_confidence': (0, 255, 0),      # Green
            'medium_confidence': (255, 165, 0),  # Orange
            'low_confidence': (255, 0, 0),       # Red
            'text': (255, 255, 255),             # White
            'box': (0, 255, 255)                 # Cyan
        }
    
    def visualize_ocr_detection(
        self,
        image_path: str,
        words: List[str],
        boxes: List[List[int]],
        confidences: Optional[List[float]] = None
    ) -> str:
        """
        Visualize OCR detection with bounding boxes and confidence scores.
        
        Args:
            image_path: Path to original image
            words: List of detected words
            boxes: List of bounding boxes [x0, y0, x1, y1]
            confidences: Optional confidence scores for each word
            
        Returns:
            Base64 encoded image string
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Convert to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width = image.shape[:2]
            
            # Create overlay
            overlay = image.copy()
            
            # Draw each word with bounding box
            for idx, (word, box) in enumerate(zip(words, boxes)):
                # Denormalize box coordinates if needed (0-1000 scale)
                if max(box) > width:  # Normalized coordinates
                    x0 = int(box[0] * width / 1000)
                    y0 = int(box[1] * height / 1000)
                    x1 = int(box[2] * width / 1000)
                    y1 = int(box[3] * height / 1000)
                else:
                    x0, y0, x1, y1 = box
                
                # Determine color based on confidence
                if confidences and idx < len(confidences):
                    conf = confidences[idx]
                    if conf > 0.8:
                        color = self.colors['high_confidence']
                    elif conf > 0.5:
                        color = self.colors['medium_confidence']
                    else:
                        color = self.colors['low_confidence']
                else:
                    color = self.colors['box']
                
                # Draw bounding box
                cv2.rectangle(overlay, (x0, y0), (x1, y1), color, 2)
                
                # Draw word text above box
                text = f"{word}"
                if confidences and idx < len(confidences):
                    text += f" ({confidences[idx]:.2f})"
                
                # Add background for text
                (text_width, text_height), _ = cv2.getTextSize(
                    text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
                )
                cv2.rectangle(
                    overlay,
                    (x0, y0 - text_height - 5),
                    (x0 + text_width, y0),
                    color,
                    -1
                )
                
                # Draw text
                cv2.putText(
                    overlay,
                    text,
                    (x0, y0 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 0),
                    1
                )
            
            # Blend overlay with original
            result = cv2.addWeighted(image, 0.7, overlay, 0.3, 0)
            
            # Convert to base64
            _, buffer = cv2.imencode('.jpg', cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            return f"data:image/jpeg;base64,{img_base64}"
            
        except Exception as e:
            logger.error(f"Visualization error: {e}")
            return ""
    
    def visualize_preprocessing_steps(self, image_path: str) -> Dict[str, str]:
        """
        Show preprocessing steps for handwriting detection.
        
        Args:
            image_path: Path to original image
            
        Returns:
            Dictionary with base64 encoded images for each step
        """
        try:
            # Read original image
            original = cv2.imread(image_path)
            if original is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            steps = {}
            
            # Step 1: Original
            _, buffer = cv2.imencode('.jpg', original)
            steps['1_original'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            # Step 2: Grayscale
            gray = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
            _, buffer = cv2.imencode('.jpg', gray)
            steps['2_grayscale'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            # Step 3: Denoising
            denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
            _, buffer = cv2.imencode('.jpg', denoised)
            steps['3_denoised'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            # Step 4: Thresholding
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            _, buffer = cv2.imencode('.jpg', thresh)
            steps['4_threshold'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            # Step 5: Morphological operations
            kernel = np.ones((2, 2), np.uint8)
            morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            _, buffer = cv2.imencode('.jpg', morph)
            steps['5_morphology'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            # Step 6: Edge detection
            edges = cv2.Canny(morph, 50, 150)
            _, buffer = cv2.imencode('.jpg', edges)
            steps['6_edges'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            return steps
            
        except Exception as e:
            logger.error(f"Preprocessing visualization error: {e}")
            return {}
    
    def visualize_attention_map(
        self,
        image_path: str,
        attention_weights: np.ndarray
    ) -> str:
        """
        Visualize model attention map showing where it focuses.
        
        Args:
            image_path: Path to original image
            attention_weights: Attention weights from model
            
        Returns:
            Base64 encoded heatmap image
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Resize attention map to match image size
            attention_resized = cv2.resize(
                attention_weights,
                (image.shape[1], image.shape[0])
            )
            
            # Normalize to 0-255
            attention_normalized = (attention_resized * 255).astype(np.uint8)
            
            # Apply colormap
            heatmap = cv2.applyColorMap(attention_normalized, cv2.COLORMAP_JET)
            heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
            
            # Blend with original image
            result = cv2.addWeighted(image, 0.6, heatmap, 0.4, 0)
            
            # Convert to base64
            _, buffer = cv2.imencode('.jpg', cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            return f"data:image/jpeg;base64,{img_base64}"
            
        except Exception as e:
            logger.error(f"Attention map visualization error: {e}")
            return ""
    
    def create_detection_report(
        self,
        image_path: str,
        words: List[str],
        boxes: List[List[int]],
        confidences: Optional[List[float]] = None,
        extracted_text: str = "",
        processing_time: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create comprehensive detection report with visualizations.
        
        Args:
            image_path: Path to original image
            words: Detected words
            boxes: Bounding boxes
            confidences: Confidence scores
            extracted_text: Final extracted text
            processing_time: Time taken for processing
            
        Returns:
            Dictionary with report data and visualizations
        """
        try:
            # Generate visualizations
            detection_viz = self.visualize_ocr_detection(
                image_path, words, boxes, confidences
            )
            
            preprocessing_steps = self.visualize_preprocessing_steps(image_path)
            
            # Calculate statistics
            total_words = len(words)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            high_conf_count = sum(1 for c in confidences if c > 0.8) if confidences else 0
            low_conf_count = sum(1 for c in confidences if c < 0.5) if confidences else 0
            
            # Word-level details
            word_details = []
            for idx, word in enumerate(words):
                detail = {
                    'word': word,
                    'position': idx + 1,
                    'bbox': boxes[idx] if idx < len(boxes) else None,
                    'confidence': confidences[idx] if confidences and idx < len(confidences) else None
                }
                word_details.append(detail)
            
            report = {
                'success': True,
                'image_path': image_path,
                'processing_time': processing_time,
                'statistics': {
                    'total_words': total_words,
                    'average_confidence': float(avg_confidence),
                    'high_confidence_words': high_conf_count,
                    'low_confidence_words': low_conf_count
                },
                'extracted_text': extracted_text,
                'word_details': word_details,
                'visualizations': {
                    'detection': detection_viz,
                    'preprocessing_steps': preprocessing_steps
                }
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Report generation error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def visualize_character_segmentation(
        self,
        image_path: str,
        save_path: Optional[str] = None
    ) -> str:
        """
        Visualize character-level segmentation.
        
        Args:
            image_path: Path to image
            save_path: Optional path to save visualization
            
        Returns:
            Base64 encoded image or path to saved file
        """
        try:
            # Read and preprocess image
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Threshold
            _, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            
            # Find contours (characters)
            contours, _ = cv2.findContours(
                binary,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )
            
            # Draw contours on color image
            color_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            
            for idx, contour in enumerate(contours):
                # Get bounding box
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter small contours (noise)
                if w > 5 and h > 5:
                    # Draw bounding box
                    cv2.rectangle(color_image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    
                    # Add character number
                    cv2.putText(
                        color_image,
                        str(idx),
                        (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (255, 0, 0),
                        1
                    )
            
            # Convert to base64
            _, buffer = cv2.imencode('.jpg', color_image)
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            return f"data:image/jpeg;base64,{img_base64}"
            
        except Exception as e:
            logger.error(f"Character segmentation visualization error: {e}")
            return ""
    
    def visualize_layoutlm_extraction(
        self,
        image_path: str,
        words: List[str],
        boxes: List[List[int]],
        extracted_data: Dict[str, Any]
    ) -> str:
        """
        Visualize LayoutLM extraction with labeled regions.
        
        Args:
            image_path: Path to original image
            words: Detected words
            boxes: Bounding boxes (normalized 0-1000)
            extracted_data: Extracted structured data from LayoutLM
            
        Returns:
            Base64 encoded visualization
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width = image.shape[:2]
            
            # Create overlay
            overlay = image.copy()
            
            # Color mapping for different fields
            field_colors = {
                'patient_name': (255, 100, 100),    # Light red
                'doctor_name': (100, 255, 100),     # Light green
                'date': (100, 100, 255),            # Light blue
                'medicines': (255, 255, 100),       # Yellow
                'dosage': (255, 150, 100),          # Orange
                'frequency': (150, 100, 255),       # Purple
                'duration': (100, 255, 255),        # Cyan
                'diagnosis': (255, 100, 255),       # Magenta
                'instructions': (200, 200, 200)     # Gray
            }
            
            # Draw all word boxes first
            for word, box in zip(words, boxes):
                # Denormalize coordinates
                x0 = int(box[0] * width / 1000)
                y0 = int(box[1] * height / 1000)
                x1 = int(box[2] * width / 1000)
                y1 = int(box[3] * height / 1000)
                
                # Draw light box for all words
                cv2.rectangle(overlay, (x0, y0), (x1, y1), (200, 200, 200), 1)
            
            # Highlight extracted fields
            for field_name, field_value in extracted_data.items():
                if field_value and field_name in field_colors:
                    color = field_colors[field_name]
                    
                    # Find words that match this field value
                    if isinstance(field_value, str):
                        field_words = field_value.split()
                        
                        for field_word in field_words:
                            for idx, word in enumerate(words):
                                if field_word.lower() in word.lower():
                                    box = boxes[idx]
                                    x0 = int(box[0] * width / 1000)
                                    y0 = int(box[1] * height / 1000)
                                    x1 = int(box[2] * width / 1000)
                                    y1 = int(box[3] * height / 1000)
                                    
                                    # Draw highlighted box
                                    cv2.rectangle(overlay, (x0, y0), (x1, y1), color, 3)
                                    
                                    # Add label
                                    label = field_name.replace('_', ' ').title()
                                    cv2.putText(
                                        overlay,
                                        label,
                                        (x0, y0 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX,
                                        0.5,
                                        color,
                                        2
                                    )
            
            # Add legend
            legend_y = 30
            for field_name, color in field_colors.items():
                label = field_name.replace('_', ' ').title()
                cv2.rectangle(overlay, (10, legend_y), (30, legend_y + 20), color, -1)
                cv2.putText(
                    overlay,
                    label,
                    (40, legend_y + 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2
                )
                cv2.putText(
                    overlay,
                    label,
                    (40, legend_y + 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 0),
                    1
                )
                legend_y += 30
            
            # Blend
            result = cv2.addWeighted(image, 0.5, overlay, 0.5, 0)
            
            # Convert to base64
            _, buffer = cv2.imencode('.jpg', cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            return f"data:image/jpeg;base64,{img_base64}"
            
        except Exception as e:
            logger.error(f"LayoutLM visualization error: {e}")
            return ""
    
    def create_model_comparison_visualization(
        self,
        image_path: str,
        layoutlm_result: Dict[str, Any],
        custom_model_result: Optional[Dict[str, Any]] = None,
        mock_result: Optional[Dict[str, Any]] = None
    ) -> Dict[str, str]:
        """
        Create side-by-side comparison of different model outputs.
        
        Args:
            image_path: Path to original image
            layoutlm_result: LayoutLM extraction result
            custom_model_result: Custom model result
            mock_result: Mock OCR result
            
        Returns:
            Dictionary with visualizations for each model
        """
        visualizations = {}
        
        try:
            # LayoutLM visualization
            if layoutlm_result and layoutlm_result.get('success'):
                from app.services.layoutlm_service import layoutlm_service
                words, boxes = layoutlm_service.extract_text_with_boxes(image_path)
                
                layoutlm_viz = self.visualize_layoutlm_extraction(
                    image_path,
                    words,
                    boxes,
                    layoutlm_result.get('extracted_data', {})
                )
                visualizations['layoutlm'] = layoutlm_viz
                
                # Also create OCR detection visualization
                ocr_viz = self.visualize_ocr_detection(image_path, words, boxes)
                visualizations['layoutlm_ocr'] = ocr_viz
            
            # Original image
            image = cv2.imread(image_path)
            if image is not None:
                _, buffer = cv2.imencode('.jpg', image)
                visualizations['original'] = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
            
            return visualizations
            
        except Exception as e:
            logger.error(f"Model comparison visualization error: {e}")
            return {}
    
    def create_confidence_chart(
        self,
        words: List[str],
        confidences: List[float]
    ) -> str:
        """
        Create bar chart showing confidence scores for each word.
        
        Args:
            words: List of words
            confidences: Confidence scores
            
        Returns:
            Base64 encoded chart image
        """
        try:
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Create bars with color coding
            colors = []
            for conf in confidences:
                if conf > 0.8:
                    colors.append('green')
                elif conf > 0.5:
                    colors.append('orange')
                else:
                    colors.append('red')
            
            # Plot bars
            bars = ax.bar(range(len(words)), confidences, color=colors)
            
            # Customize chart
            ax.set_xlabel('Words', fontsize=12)
            ax.set_ylabel('Confidence Score', fontsize=12)
            ax.set_title('Word Detection Confidence Scores', fontsize=14, fontweight='bold')
            ax.set_ylim([0, 1])
            ax.axhline(y=0.8, color='green', linestyle='--', alpha=0.3, label='High Confidence')
            ax.axhline(y=0.5, color='orange', linestyle='--', alpha=0.3, label='Medium Confidence')
            
            # Set x-axis labels
            ax.set_xticks(range(len(words)))
            ax.set_xticklabels(words, rotation=45, ha='right')
            
            # Add legend
            ax.legend()
            
            # Add grid
            ax.grid(axis='y', alpha=0.3)
            
            # Tight layout
            plt.tight_layout()
            
            # Convert to base64
            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
            plt.close()
            
            return f"data:image/png;base64,{img_base64}"
            
        except Exception as e:
            logger.error(f"Chart creation error: {e}")
            return ""


# Singleton instance
visualization_service = VisualizationService()
