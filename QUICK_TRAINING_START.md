# Quick Start: Train Your Own Handwriting OCR Model

This guide will help you train a custom OCR model using your own prescription images.

## Prerequisites

1. Backend server running
2. At least 50-100 prescription images with known text
3. Python environment with dependencies installed

## Method 1: Quick Training (Using Existing Data)

If you already have prescriptions in the database:

```bash
# Step 1: Check current training data
python train_model.py --stats-only

# Step 2: Collect from database
python train_model.py --collect

# Step 3: Train the model
python train_model.py --epochs 50 --batch-size 16
```

## Method 2: Manual Training Data Preparation

If you have prescription images and want to add them manually:

### Step 1: Organize Your Data

Create a folder structure:
```
my_prescriptions/
├── prescription_001.jpg
├── prescription_002.jpg
├── prescription_003.jpg
└── ...
```

### Step 2: Create Labels File

```bash
# Create a sample labels file
python prepare_training_data.py --create-sample
```

This creates `labels.txt`. Edit it to add your data:

```
prescription_001.jpg|Amoxicillin 500mg TDS x 7 days
prescription_002.jpg|Paracetamol 650mg SOS for fever
prescription_003.jpg|Cetirizine 10mg OD x 5 days
```

### Step 3: Import Training Data

```bash
python prepare_training_data.py \
  --images-dir ./my_prescriptions \
  --labels-file labels.txt
```

### Step 4: Train the Model

```bash
python train_model.py --epochs 50
```

## Method 3: Using the API

### Step 1: Upload Training Images

```bash
# Login first to get token
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | jq -r '.access_token')

# Upload training image with corrected text
curl -X POST http://localhost:8000/api/v1/training/upload-training-image \
  -H "Authorization: Bearer $TOKEN" \
  -F "image=@prescription.jpg" \
  -F "corrected_text=Amoxicillin 500mg TDS x 7 days"
```

### Step 2: Check Statistics

```bash
curl -X GET http://localhost:8000/api/v1/training/stats \
  -H "Authorization: Bearer $TOKEN"
```

### Step 3: Train via API

```bash
curl -X POST http://localhost:8000/api/v1/training/train \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 50,
    "batch_size": 16,
    "train_split": 0.8
  }'
```

## Understanding Training Parameters

### Epochs
- **What**: Number of times the model sees all training data
- **Recommended**: 30-50 for initial training
- **More epochs**: Better accuracy but longer training time

### Batch Size
- **What**: Number of images processed together
- **Recommended**: 16 (reduce to 8 if memory issues)
- **Larger batch**: Faster training but needs more memory

### Train Split
- **What**: Percentage of data used for training vs validation
- **Recommended**: 0.8 (80% train, 20% validation)
- **Purpose**: Validation data checks if model generalizes well

## Training Time Estimates

| Samples | Epochs | Approximate Time |
|---------|--------|------------------|
| 50      | 30     | 5-10 minutes     |
| 100     | 50     | 15-25 minutes    |
| 500     | 50     | 45-90 minutes    |
| 1000+   | 50     | 2-4 hours        |

*Times vary based on CPU/GPU and image complexity*

## After Training

### Test the Model

```python
from app.services.ocr_service import ocr_service

# Use your trained model
text = await ocr_service.extract_text(
    "test_prescription.jpg",
    use_custom_model=True
)
print(text)
```

### Update OCR Service

Edit `app/services/ocr_service.py`:

```python
async def extract_text(self, image_path: str) -> Optional[str]:
    # Change this line to use custom model by default
    result = await self.extract_text(image_path, use_custom_model=True)
```

## Improving Model Accuracy

### 1. Add More Data
- Collect 100+ diverse samples
- Include different handwriting styles
- Vary image quality and lighting

### 2. Correct Errors
When the model makes mistakes:
```bash
# Add the corrected version to training data
curl -X POST http://localhost:8000/api/v1/training/add-sample \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "uploads/prescription_123.jpg",
    "corrected_text": "Corrected text here"
  }'
```

### 3. Retrain Periodically
```bash
# Retrain with new data every month or after 50+ new samples
python train_model.py --collect --epochs 30
```

## Troubleshooting

### "Not enough training data"
- Need at least 10 samples to start
- Recommended: 50+ for decent accuracy
- Solution: Add more samples using methods above

### "Out of memory"
- Reduce batch size: `--batch-size 8` or `--batch-size 4`
- Close other applications
- Use smaller images (automatic resizing helps)

### "Model not improving"
- Add more diverse training data
- Increase epochs: `--epochs 100`
- Check if labels are accurate

### "Predictions are wrong"
- Model needs more training data (100+ samples)
- Ensure training labels are correct
- Try training for more epochs

## Production Deployment

1. **Train on development machine** with all your data
2. **Copy model files** to production:
   ```bash
   # Copy these files to production server
   models/handwriting_ocr.h5
   models/handwriting_ocr_vocab.pkl
   ```
3. **Enable in production** by setting `use_custom_model=True`

## Continuous Learning

Set up a workflow:
1. Users upload prescriptions
2. System uses current model for OCR
3. Users review and correct errors
4. Corrections added to training data
5. Retrain model monthly
6. Deploy updated model

This creates a self-improving system!

## Need Help?

- Check `TRAINING_GUIDE.md` for detailed documentation
- Review training logs in console output
- Check `training_data/annotations.json` for your data
- Verify model exists: `models/handwriting_ocr.h5`

## Quick Commands Reference

```bash
# Show statistics
python train_model.py --stats-only

# Collect and train
python train_model.py --collect --epochs 50

# Create sample labels file
python prepare_training_data.py --create-sample

# Import training data
python prepare_training_data.py --images-dir ./images --labels-file labels.txt

# Train with custom parameters
python train_model.py --epochs 100 --batch-size 8 --train-split 0.85
```
