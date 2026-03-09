"""Training service for handwriting OCR model."""
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
from datetime import datetime

from app.services.handwriting_model import handwriting_model
from app.utils.logging import get_logger
from app.utils.database import SessionLocal
from app.models import Prescription

logger = get_logger(__name__)


class TrainingService:
    """Service for training and managing the handwriting OCR model."""
    
    def __init__(self):
        self.training_data_dir = "training_data"
        self.annotations_file = os.path.join(self.training_data_dir, "annotations.json")
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories."""
        os.makedirs(self.training_data_dir, exist_ok=True)
        os.makedirs("models", exist_ok=True)
    
    def add_training_sample(
        self,
        image_path: str,
        corrected_text: str,
        prescription_id: Optional[int] = None
    ) -> bool:
        """
        Add a training sample with human-corrected text.
        
        Args:
            image_path: Path to prescription image
            corrected_text: Human-corrected OCR text
            prescription_id: Optional prescription ID for tracking
            
        Returns:
            Success status
        """
        try:
            # Load existing annotations
            annotations = self._load_annotations()
            
            # Add new sample
            sample = {
                'image_path': image_path,
                'text': corrected_text,
                'prescription_id': prescription_id,
                'added_at': datetime.now().isoformat()
            }
            
            annotations.append(sample)
            
            # Save annotations
            self._save_annotations(annotations)
            
            logger.info(f"Added training sample: {image_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding training sample: {e}")
            return False
    
    def collect_from_database(self, min_confidence: float = 0.8) -> int:
        """
        Collect training data from verified prescriptions in database.
        
        Args:
            min_confidence: Minimum confidence threshold for auto-collection
            
        Returns:
            Number of samples collected
        """
        db = SessionLocal()
        count = 0
        
        try:
            # Get verified prescriptions with OCR text
            prescriptions = db.query(Prescription).filter(
                Prescription.needs_review == False,
                Prescription.raw_ocr_text.isnot(None),
                Prescription.image_path.isnot(None)
            ).all()
            
            for prescription in prescriptions:
                # Add to training data
                if self.add_training_sample(
                    prescription.image_path,
                    prescription.raw_ocr_text,
                    prescription.id
                ):
                    count += 1
            
            logger.info(f"Collected {count} training samples from database")
            return count
            
        except Exception as e:
            logger.error(f"Error collecting from database: {e}")
            return 0
        finally:
            db.close()
    
    def prepare_training_data(
        self,
        train_split: float = 0.8
    ) -> Dict[str, Any]:
        """
        Prepare training and validation datasets.
        
        Args:
            train_split: Fraction of data to use for training
            
        Returns:
            Dictionary with training statistics
        """
        annotations = self._load_annotations()
        
        if not annotations:
            raise ValueError("No training data available")
        
        # Split data
        split_idx = int(len(annotations) * train_split)
        train_data = annotations[:split_idx]
        val_data = annotations[split_idx:]
        
        # Extract paths and labels
        train_images = [s['image_path'] for s in train_data]
        train_labels = [s['text'] for s in train_data]
        
        val_images = [s['image_path'] for s in val_data]
        val_labels = [s['text'] for s in val_data]
        
        return {
            'train_images': train_images,
            'train_labels': train_labels,
            'val_images': val_images,
            'val_labels': val_labels,
            'train_count': len(train_images),
            'val_count': len(val_images),
            'total_count': len(annotations)
        }
    
    def train_model(
        self,
        epochs: int = 50,
        batch_size: int = 16,
        train_split: float = 0.8
    ) -> Dict[str, Any]:
        """
        Train the handwriting OCR model.
        
        Args:
            epochs: Number of training epochs
            batch_size: Batch size for training
            train_split: Fraction of data for training
            
        Returns:
            Training results and statistics
        """
        logger.info("Preparing training data...")
        
        # Prepare data
        data = self.prepare_training_data(train_split)
        
        logger.info(f"Training with {data['train_count']} samples, "
                   f"validating with {data['val_count']} samples")
        
        # Train model
        history = handwriting_model.train(
            train_images=data['train_images'],
            train_labels=data['train_labels'],
            val_images=data['val_images'],
            val_labels=data['val_labels'],
            epochs=epochs,
            batch_size=batch_size
        )
        
        # Get final metrics
        final_loss = history.history['loss'][-1]
        final_val_loss = history.history.get('val_loss', [None])[-1]
        
        results = {
            'success': True,
            'epochs_trained': len(history.history['loss']),
            'final_loss': float(final_loss),
            'final_val_loss': float(final_val_loss) if final_val_loss else None,
            'train_samples': data['train_count'],
            'val_samples': data['val_count'],
            'trained_at': datetime.now().isoformat()
        }
        
        logger.info(f"Training completed: {results}")
        
        return results
    
    def evaluate_model(self, test_images: List[str], test_labels: List[str]) -> Dict[str, Any]:
        """
        Evaluate model performance.
        
        Args:
            test_images: List of test image paths
            test_labels: List of ground truth labels
            
        Returns:
            Evaluation metrics
        """
        correct = 0
        total = len(test_images)
        
        for img_path, true_label in zip(test_images, test_labels):
            try:
                predicted = handwriting_model.predict(img_path)
                if predicted.strip().lower() == true_label.strip().lower():
                    correct += 1
            except Exception as e:
                logger.error(f"Error evaluating {img_path}: {e}")
        
        accuracy = correct / total if total > 0 else 0
        
        return {
            'accuracy': accuracy,
            'correct': correct,
            'total': total
        }
    
    def get_training_stats(self) -> Dict[str, Any]:
        """Get statistics about training data."""
        annotations = self._load_annotations()
        
        return {
            'total_samples': len(annotations),
            'has_model': os.path.exists(handwriting_model.model_path),
            'model_path': handwriting_model.model_path,
            'annotations_file': self.annotations_file
        }
    
    def _load_annotations(self) -> List[Dict[str, Any]]:
        """Load annotations from file."""
        if os.path.exists(self.annotations_file):
            with open(self.annotations_file, 'r') as f:
                return json.load(f)
        return []
    
    def _save_annotations(self, annotations: List[Dict[str, Any]]):
        """Save annotations to file."""
        with open(self.annotations_file, 'w') as f:
            json.dump(annotations, f, indent=2)


# Singleton instance
training_service = TrainingService()
