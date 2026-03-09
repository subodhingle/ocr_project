"""LayoutLM-based document understanding service for prescription extraction."""
import torch
from transformers import AutoTokenizer, LayoutLMForQuestionAnswering
from PIL import Image
import pytesseract
from typing import Dict, List, Optional, Any, Tuple
import os

from app.utils.logging import get_logger

logger = get_logger(__name__)


class LayoutLMService:
    """Service for document understanding using LayoutLM model."""
    
    def __init__(self):
        self.model_name = "impira/layoutlm-document-qa"
        self.tokenizer = None
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()
    
    def _load_model(self):
        """Load LayoutLM model and tokenizer."""
        try:
            logger.info(f"Loading LayoutLM model: {self.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                add_prefix_space=True
            )
            
            # Use float16 for faster inference if CUDA available
            dtype = torch.float16 if self.device == "cuda" else torch.float32
            
            self.model = LayoutLMForQuestionAnswering.from_pretrained(
                self.model_name,
                torch_dtype=dtype
            )
            self.model.to(self.device)
            self.model.eval()
            
            logger.info(f"LayoutLM model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load LayoutLM model: {e}")
            self.model = None
            self.tokenizer = None
    
    def extract_text_with_boxes(self, image_path: str) -> Tuple[List[str], List[List[int]]]:
        """
        Extract text and bounding boxes from image using Tesseract OCR.
        
        Args:
            image_path: Path to prescription image
            
        Returns:
            Tuple of (words, bounding_boxes)
        """
        try:
            # Open image
            image = Image.open(image_path)
            
            # Get OCR data with bounding boxes
            ocr_data = pytesseract.image_to_data(
                image,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract words and boxes
            words = []
            boxes = []
            
            for i in range(len(ocr_data['text'])):
                word = ocr_data['text'][i].strip()
                if word:  # Skip empty strings
                    words.append(word)
                    
                    # Bounding box: [x0, y0, x1, y1]
                    x = ocr_data['left'][i]
                    y = ocr_data['top'][i]
                    w = ocr_data['width'][i]
                    h = ocr_data['height'][i]
                    
                    # Normalize to 0-1000 scale (LayoutLM expects this)
                    img_width, img_height = image.size
                    box = [
                        int(1000 * x / img_width),
                        int(1000 * y / img_height),
                        int(1000 * (x + w) / img_width),
                        int(1000 * (y + h) / img_height)
                    ]
                    boxes.append(box)
            
            logger.info(f"Extracted {len(words)} words from {image_path}")
            return words, boxes
            
        except Exception as e:
            logger.error(f"Error extracting text with boxes: {e}")
            return [], []
    
    def answer_question(
        self,
        question: str,
        words: List[str],
        boxes: List[List[int]]
    ) -> str:
        """
        Answer a question about the document using LayoutLM.
        
        Args:
            question: Question to ask about the document
            words: List of words from OCR
            boxes: List of bounding boxes for each word
            
        Returns:
            Answer extracted from the document
        """
        if not self.model or not self.tokenizer:
            logger.error("LayoutLM model not loaded")
            return ""
        
        try:
            # Tokenize question and words
            encoding = self.tokenizer(
                question.split(),
                words,
                is_split_into_words=True,
                return_token_type_ids=True,
                return_tensors="pt"
            )
            
            # Build bounding boxes for tokens
            bbox = []
            for i, s, w in zip(
                encoding.input_ids[0],
                encoding.sequence_ids(0),
                encoding.word_ids(0)
            ):
                if s == 1:  # Word token
                    bbox.append(boxes[w])
                elif i == self.tokenizer.sep_token_id:  # SEP token
                    bbox.append([1000] * 4)
                else:  # CLS, PAD, etc.
                    bbox.append([0] * 4)
            
            encoding["bbox"] = torch.tensor([bbox])
            
            # Move to device
            encoding = {k: v.to(self.device) for k, v in encoding.items()}
            
            # Get word IDs for mapping back to words
            word_ids = encoding.word_ids(0)
            
            # Run model
            with torch.no_grad():
                outputs = self.model(**encoding)
            
            # Get predictions
            start_scores = outputs.start_logits
            end_scores = outputs.end_logits
            
            # Find answer span
            start_idx = start_scores.argmax(-1).item()
            end_idx = end_scores.argmax(-1).item()
            
            # Map back to words
            start_word = word_ids[start_idx]
            end_word = word_ids[end_idx]
            
            if start_word is None or end_word is None:
                return ""
            
            # Extract answer
            answer = " ".join(words[start_word:end_word + 1])
            
            logger.info(f"Question: '{question}' -> Answer: '{answer}'")
            return answer
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return ""
    
    def extract_prescription_data(self, image_path: str) -> Dict[str, Any]:
        """
        Extract structured prescription data using LayoutLM.
        
        Args:
            image_path: Path to prescription image
            
        Returns:
            Dictionary with extracted prescription information
        """
        # Extract text and boxes
        words, boxes = self.extract_text_with_boxes(image_path)
        
        if not words:
            logger.error("No text extracted from image")
            return {
                'success': False,
                'error': 'No text found in image'
            }
        
        # Define questions to extract prescription information
        questions = {
            'patient_name': "What is the patient's name?",
            'doctor_name': "What is the doctor's name?",
            'date': "What is the date?",
            'medicines': "What medicines are prescribed?",
            'dosage': "What is the dosage?",
            'frequency': "What is the frequency?",
            'duration': "What is the duration?",
            'diagnosis': "What is the diagnosis?",
            'instructions': "What are the instructions?"
        }
        
        # Extract answers for each question
        extracted_data = {}
        for key, question in questions.items():
            answer = self.answer_question(question, words, boxes)
            extracted_data[key] = answer if answer else None
        
        # Combine all text for raw OCR
        raw_text = " ".join(words)
        
        return {
            'success': True,
            'raw_text': raw_text,
            'extracted_data': extracted_data,
            'word_count': len(words)
        }
    
    def extract_medicines_list(self, image_path: str) -> List[Dict[str, str]]:
        """
        Extract list of medicines with details from prescription.
        
        Args:
            image_path: Path to prescription image
            
        Returns:
            List of medicine dictionaries
        """
        words, boxes = self.extract_text_with_boxes(image_path)
        
        if not words:
            return []
        
        medicines = []
        
        # Ask about each medicine component
        medicine_questions = [
            "What is the first medicine?",
            "What is the second medicine?",
            "What is the third medicine?",
            "What is the fourth medicine?",
            "What is the fifth medicine?"
        ]
        
        for question in medicine_questions:
            medicine_name = self.answer_question(question, words, boxes)
            
            if medicine_name:
                # Get details for this medicine
                dosage = self.answer_question(
                    f"What is the dosage of {medicine_name}?",
                    words,
                    boxes
                )
                frequency = self.answer_question(
                    f"What is the frequency of {medicine_name}?",
                    words,
                    boxes
                )
                duration = self.answer_question(
                    f"What is the duration of {medicine_name}?",
                    words,
                    boxes
                )
                
                medicines.append({
                    'name': medicine_name,
                    'dosage': dosage if dosage else None,
                    'frequency': frequency if frequency else None,
                    'duration': duration if duration else None
                })
        
        # Filter out empty results
        medicines = [m for m in medicines if m['name']]
        
        logger.info(f"Extracted {len(medicines)} medicines from prescription")
        return medicines


# Singleton instance
layoutlm_service = LayoutLMService()
