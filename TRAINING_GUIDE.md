# Handwriting OCR Model Training Guide

## Overview

This system includes a custom deep learning model for handwritten prescription recognition. The model uses a CNN-RNN architecture with CTC loss for sequence-to-sequence learning.

## Architecture

### Model Components

1. **CNN Feature Extractor**
   - 4 convolutional layers (32, 64, 128, 256 filters)
   - Max pooling after each conv layer
   - Extracts visual features from prescription images

2. **RNN Sequence Modeler**
   - 2 Bidirectional LSTM layers (128, 64 units)
   - Processes sequential features
   - Captures context and relationships

3. **CTC Decoder**
   - Connectionist Temporal Classification
   - Handles variable-length sequences
   - No need for character-level alignment

### Input Specifications

- **Image Size**: 512x64 pixels (width x height)
- **Color**: Grayscale
- **Format**: PNG, JPG, JPEG
- **Preprocessing**: Auto-normalized to [0, 1]

## Training Workflow

### Step 1: Collect Training Data

There are three ways to collect training data:

#### A. From Database (Automatic)
```bash
# Collect verified prescriptions from database
curl -X POST http://localhost:8000/api/v1/training/collect-from-db \
  -H "Authorization: Bearer YOUR_TOKEN"
```

This collects all prescriptions that have been:
- Verified by users (needs_review = False)
- Successfully processed with OCR text
- Have associated images

#### B. Upload Training Images (Manual)
```bash
# Upload image with corrected text
curl -X POST http://localhost:8000/api/v1/training/upload-training-image \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "image=@prescription.jpg" \
  -F "corrected_text=Amoxicillin 500mg TDS x 7 days"
```

#### C. Add Existing Images (Programmatic)
```python
from app.services.training_service import training_service

training_service.add_training_sample(
    image_path="path/to/prescription.jpg",
    corrected_text="Paracetamol 650mg SOS for fever",
    prescription_id=123
)
```

### Step 2: Check Training Statistics

```bash
curl -X GET http://localhost:8000/api/v1/training/stats \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "success": true,
  "message": "Training statistics retrieved",
  "stats": {
    "total_samples": 150,
    "has_model": false,
    "model_path": "models/handwriting_ocr.h5",
    "annotations_file": "training_data/annotations.json"
  }
}
```

### Step 3: Train the Model

```bash
curl -X POST http://localhost:8000/api/v1/training/train \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 50,
    "batch_size": 16,
    "train_split": 0.8
  }'
```

**Parameters:**
- `epochs`: Number of training iterations (default: 50)
- `batch_size`: Samples per batch (default: 16)
- `train_split`: Fraction for training vs validation (default: 0.8)

**Training Time:**
- ~100 samples: 10-20 minutes
- ~500 samples: 30-60 minutes
- ~1000+ samples: 1-3 hours

### Step 4: Use the Trained Model

Once trained, the model is automatically saved and can be used for OCR:

```python
from app.services.ocr_service import ocr_service

# Use custom model instead of mock/API
text = await ocr_service.extract_text(
    image_path="prescription.jpg",
    use_custom_model=True
)
```

## Training Data Format

Training data is stored in `training_data/annotations.json`:

```json
[
  {
    "image_path": "uploads/prescription1.jpg",
    "text": "Amoxicillin 500mg TDS x 7 days\nParacetamol 650mg SOS",
    "prescription_id": 123,
    "added_at": "2026-02-26T10:30:00"
  }
]
```

## Best Practices

### Data Collection

1. **Minimum Samples**: Start with at least 100 samples
2. **Diversity**: Include various handwriting styles
3. **Quality**: Ensure images are clear and readable
4. **Accuracy**: Double-check corrected text for accuracy

### Training Tips

1. **Start Small**: Begin with 20-30 epochs to test
2. **Monitor Loss**: Check validation loss to avoid overfitting
3. **Batch Size**: Reduce if you encounter memory errors
4. **Incremental Training**: Add more data and retrain periodically

### Data Augmentation

The model automatically applies:
- Normalization
- Resizing
- Grayscale conversion

For better results, manually add:
- Different lighting conditions
- Various image qualities
- Multiple handwriting styles

## Model Performance

### Expected Accuracy

- **100 samples**: 60-70% character accuracy
- **500 samples**: 75-85% character accuracy
- **1000+ samples**: 85-95% character accuracy

### Evaluation

```python
from app.services.training_service import training_service

results = training_service.evaluate_model(
    test_images=["test1.jpg", "test2.jpg"],
    test_labels=["text1", "text2"]
)

print(f"Accuracy: {results['accuracy']:.2%}")
```

## Troubleshooting

### Issue: "No training data available"
**Solution**: Add training samples first using one of the collection methods

### Issue: Out of memory during training
**Solution**: Reduce batch_size to 8 or 4

### Issue: Model not improving
**Solution**: 
- Add more diverse training data
- Increase epochs
- Check data quality

### Issue: Predictions are gibberish
**Solution**:
- Model needs more training data
- Ensure vocabulary is built correctly
- Check image preprocessing

## Advanced Configuration

### Custom Model Parameters

Edit `app/services/handwriting_model.py`:

```python
class HandwritingOCRModel:
    def __init__(self):
        self.img_height = 64      # Increase for better quality
        self.img_width = 512      # Increase for longer text
        self.max_text_length = 128  # Max characters
```

### Transfer Learning

To use a pre-trained model:

```python
# Load existing model
handwriting_model.load_model()

# Continue training with new data
handwriting_model.train(
    train_images=new_images,
    train_labels=new_labels,
    epochs=10  # Fine-tune with fewer epochs
)
```

## API Reference

### POST /api/v1/training/add-sample
Add a single training sample

### POST /api/v1/training/collect-from-db
Collect training data from verified prescriptions

### POST /api/v1/training/train
Train the model with collected data

### GET /api/v1/training/stats
Get training statistics

### POST /api/v1/training/upload-training-image
Upload image with corrected text

## Integration with Frontend

The training functionality can be integrated into the admin panel for:
- Reviewing OCR results
- Correcting errors
- Adding to training data
- Triggering model retraining

See `frontend/admin.html` for the admin interface.

## Production Deployment

1. **Train on Development**: Collect and train with real data
2. **Export Model**: Copy `models/` directory to production
3. **Enable Custom Model**: Set `use_custom_model=True` in production
4. **Monitor Performance**: Track accuracy and retrain periodically

## Continuous Improvement

1. **Collect Feedback**: Users correct OCR errors
2. **Add to Training**: Corrections become training data
3. **Retrain Periodically**: Monthly or when 100+ new samples
4. **Deploy Updated Model**: Replace model file in production

## Resources

- TensorFlow Documentation: https://www.tensorflow.org/
- CTC Loss Explanation: https://distill.pub/2017/ctc/
- OCR Best Practices: https://github.com/topics/ocr
