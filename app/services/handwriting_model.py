"""Custom Handwriting OCR Model using TensorFlow/Keras."""
import os
import numpy as np
import cv2
from typing import List, Tuple, Optional, Dict, Any
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import pickle
from pathlib import Path

from app.utils.logging import get_logger

logger = get_logger(__name__)


class HandwritingOCRModel:
    """Custom OCR model for handwritten prescription recognition."""
    
    def __init__(self, model_path: str = "models/handwriting_ocr.h5"):
        self.model_path = model_path
        self.model = None
        self.char_to_idx = {}
        self.idx_to_char = {}
        self.max_text_length = 128
        self.img_height = 64
        self.img_width = 512
        
        # Load model if exists
        if os.path.exists(model_path):
            self.load_model()
    
    def build_model(self) -> keras.Model:
        """
        Build CNN-RNN model for handwriting recognition.
        Uses CNN for feature extraction and LSTM for sequence modeling.
        """
        # Input layer
        input_img = layers.Input(
            shape=(self.img_width, self.img_height, 1),
            name='image',
            dtype='float32'
        )
        
        # CNN layers for feature extraction
        x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_img)
        x = layers.MaxPooling2D((2, 2))(x)
        
        x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        x = layers.Conv2D(256, (3, 3), activation='relu', padding='same')(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        # Reshape for RNN
        new_shape = ((self.img_width // 16), (self.img_height // 16) * 256)
        x = layers.Reshape(target_shape=new_shape)(x)
        x = layers.Dense(64, activation='relu')(x)
        
        # RNN layers for sequence modeling
        x = layers.Bidirectional(layers.LSTM(128, return_sequences=True, dropout=0.25))(x)
        x = layers.Bidirectional(layers.LSTM(64, return_sequences=True, dropout=0.25))(x)
        
        # Output layer
        output = layers.Dense(
            len(self.char_to_idx) + 1,  # +1 for CTC blank
            activation='softmax',
            name='output'
        )(x)
        
        model = keras.Model(inputs=input_img, outputs=output, name='HandwritingOCR')
        return model
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for model input.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed image array
        """
        # Read image
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Resize to model input size
        img = cv2.resize(img, (self.img_width, self.img_height))
        
        # Normalize
        img = img.astype(np.float32) / 255.0
        
        # Add channel dimension
        img = np.expand_dims(img, axis=-1)
        
        # Add batch dimension
        img = np.expand_dims(img, axis=0)
        
        return img
    
    def decode_prediction(self, prediction: np.ndarray) -> str:
        """
        Decode CTC prediction to text.
        
        Args:
            prediction: Model output array
            
        Returns:
            Decoded text string
        """
        # Get the most likely character at each timestep
        input_len = np.ones(prediction.shape[0]) * prediction.shape[1]
        
        # Use greedy decoding
        results = keras.backend.ctc_decode(
            prediction,
            input_length=input_len,
            greedy=True
        )[0][0]
        
        # Convert to text
        output_text = []
        for result in results:
            text = ''.join([self.idx_to_char.get(idx, '') for idx in result.numpy() if idx != -1])
            output_text.append(text)
        
        return output_text[0] if output_text else ""
    
    def predict(self, image_path: str) -> str:
        """
        Predict text from handwritten image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Predicted text
        """
        if self.model is None:
            raise ValueError("Model not loaded. Train or load a model first.")
        
        # Preprocess image
        img = self.preprocess_image(image_path)
        
        # Predict
        prediction = self.model.predict(img, verbose=0)
        
        # Decode
        text = self.decode_prediction(prediction)
        
        logger.info(f"Predicted text from {image_path}: {text[:50]}...")
        
        return text
    
    def prepare_training_data(
        self,
        image_paths: List[str],
        labels: List[str]
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare training data from images and labels.
        
        Args:
            image_paths: List of image file paths
            labels: List of corresponding text labels
            
        Returns:
            Tuple of (images array, labels array)
        """
        images = []
        processed_labels = []
        
        for img_path, label in zip(image_paths, labels):
            try:
                # Preprocess image
                img = self.preprocess_image(img_path)
                images.append(img[0])  # Remove batch dimension
                
                # Encode label
                encoded_label = [self.char_to_idx.get(c, 0) for c in label[:self.max_text_length]]
                processed_labels.append(encoded_label)
                
            except Exception as e:
                logger.error(f"Error processing {img_path}: {e}")
                continue
        
        return np.array(images), np.array(processed_labels)
    
    def build_character_vocabulary(self, texts: List[str]):
        """
        Build character vocabulary from training texts.
        
        Args:
            texts: List of text labels
        """
        # Get unique characters
        chars = set()
        for text in texts:
            chars.update(text)
        
        # Sort for consistency
        chars = sorted(list(chars))
        
        # Build mappings (0 reserved for padding, 1 for unknown)
        self.char_to_idx = {char: idx + 2 for idx, char in enumerate(chars)}
        self.idx_to_char = {idx: char for char, idx in self.char_to_idx.items()}
        
        logger.info(f"Built vocabulary with {len(self.char_to_idx)} characters")
    
    def train(
        self,
        train_images: List[str],
        train_labels: List[str],
        val_images: Optional[List[str]] = None,
        val_labels: Optional[List[str]] = None,
        epochs: int = 50,
        batch_size: int = 32
    ):
        """
        Train the handwriting OCR model.
        
        Args:
            train_images: List of training image paths
            train_labels: List of training text labels
            val_images: Optional validation image paths
            val_labels: Optional validation text labels
            epochs: Number of training epochs
            batch_size: Batch size for training
        """
        logger.info("Starting model training...")
        
        # Build vocabulary
        self.build_character_vocabulary(train_labels)
        
        # Build model
        self.model = self.build_model()
        
        # Compile model with CTC loss
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss=self.ctc_loss
        )
        
        # Prepare training data
        X_train, y_train = self.prepare_training_data(train_images, train_labels)
        
        # Prepare validation data if provided
        validation_data = None
        if val_images and val_labels:
            X_val, y_val = self.prepare_training_data(val_images, val_labels)
            validation_data = (X_val, y_val)
        
        # Callbacks
        callbacks = [
            keras.callbacks.ModelCheckpoint(
                self.model_path,
                save_best_only=True,
                monitor='val_loss' if validation_data else 'loss'
            ),
            keras.callbacks.EarlyStopping(
                patience=10,
                restore_best_weights=True
            ),
            keras.callbacks.ReduceLROnPlateau(
                factor=0.5,
                patience=5
            )
        ]
        
        # Train model
        history = self.model.fit(
            X_train, y_train,
            validation_data=validation_data,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks
        )
        
        logger.info("Training completed!")
        
        # Save vocabulary
        self.save_vocabulary()
        
        return history
    
    @staticmethod
    def ctc_loss(y_true, y_pred):
        """CTC loss function for training."""
        batch_len = tf.cast(tf.shape(y_true)[0], dtype="int64")
        input_length = tf.cast(tf.shape(y_pred)[1], dtype="int64")
        label_length = tf.cast(tf.shape(y_true)[1], dtype="int64")
        
        input_length = input_length * tf.ones(shape=(batch_len,), dtype="int64")
        label_length = label_length * tf.ones(shape=(batch_len,), dtype="int64")
        
        loss = keras.backend.ctc_batch_cost(y_true, y_pred, input_length, label_length)
        return loss
    
    def save_model(self):
        """Save model and vocabulary."""
        if self.model:
            self.model.save(self.model_path)
            self.save_vocabulary()
            logger.info(f"Model saved to {self.model_path}")
    
    def load_model(self):
        """Load model and vocabulary."""
        if os.path.exists(self.model_path):
            self.model = keras.models.load_model(
                self.model_path,
                custom_objects={'ctc_loss': self.ctc_loss}
            )
            self.load_vocabulary()
            logger.info(f"Model loaded from {self.model_path}")
    
    def save_vocabulary(self):
        """Save character vocabulary."""
        vocab_path = self.model_path.replace('.h5', '_vocab.pkl')
        with open(vocab_path, 'wb') as f:
            pickle.dump({
                'char_to_idx': self.char_to_idx,
                'idx_to_char': self.idx_to_char
            }, f)
    
    def load_vocabulary(self):
        """Load character vocabulary."""
        vocab_path = self.model_path.replace('.h5', '_vocab.pkl')
        if os.path.exists(vocab_path):
            with open(vocab_path, 'rb') as f:
                vocab = pickle.load(f)
                self.char_to_idx = vocab['char_to_idx']
                self.idx_to_char = vocab['idx_to_char']


# Singleton instance
handwriting_model = HandwritingOCRModel()
