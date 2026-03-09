## Handwriting Detection Visualization Guide

This guide explains how the system detects handwriting and provides visualization tools to see the detection process in action.

## Overview

The system uses multiple approaches to detect handwriting:

1. **Tesseract OCR** - Traditional OCR with bounding boxes
2. **Custom CNN-RNN Model** - Deep learning for handwriting recognition
3. **LayoutLM** - Advanced document understanding with transformers

## Visualization Features

### 1. Detection Visualization

Shows exactly how the model detects each word with:
- **Bounding boxes** around detected words
- **Confidence scores** for each detection
- **Color coding**:
  - 🟢 Green: High confidence (>80%)
  - 🟠 Orange: Medium confidence (50-80%)
  - 🔴 Red: Low confidence (<50%)

**API Endpoint:**
```bash
POST /api/v1/visualization/detect
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/visualization/detect \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "image=@prescription.jpg"
```

**Response:**
```json
{
  "success": true,
  "message": "Detection visualization created successfully",
  "data": {
    "processing_time": 1.23,
    "statistics": {
      "total_words": 45,
      "average_confidence": 0.87,
      "high_confidence_words": 38,
      "low_confidence_words": 2
    },
    "extracted_text": "Amoxicillin 500mg TDS x 7 days...",
    "word_details": [
      {
        "word": "Amoxicillin",
        "position": 1,
        "bbox": [120, 45, 280, 75],
        "confidence": 0.95
      }
    ],
    "visualizations": {
      "detection": "data:image/jpeg;base64,..."
    }
  }
}
```

### 2. Preprocessing Steps

Shows how the image is prepared for OCR:

**Steps:**
1. **Original** - Raw uploaded image
2. **Grayscale** - Converted to grayscale
3. **Denoised** - Noise removal using Non-Local Means
4. **Threshold** - Binary threshold using Otsu's method
5. **Morphology** - Morphological operations to clean up
6. **Edges** - Edge detection to find text boundaries

**API Endpoint:**
```bash
POST /api/v1/visualization/preprocessing
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/visualization/preprocessing \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "image=@prescription.jpg"
```

### 3. Character Segmentation

Shows individual character detection:
- Each character highlighted with bounding box
- Numbered for identification
- Helps understand character-level recognition

**API Endpoint:**
```bash
POST /api/v1/visualization/characters
```

### 4. Confidence Chart

Bar chart showing confidence scores for each word:
- Visual representation of detection quality
- Color-coded bars (green/orange/red)
- Statistics summary

**API Endpoint:**
```bash
POST /api/v1/visualization/confidence-chart
```

## How Detection Works

### Step 1: Image Preprocessing

```
Original Image
    ↓
Grayscale Conversion (reduces complexity)
    ↓
Noise Removal (improves clarity)
    ↓
Thresholding (separates text from background)
    ↓
Morphological Operations (cleans up artifacts)
    ↓
Ready for OCR
```

### Step 2: Text Detection

**Tesseract OCR:**
- Scans image line by line
- Detects word boundaries
- Extracts bounding boxes
- Calculates confidence scores

**Custom Model:**
```
Input Image (512x64)
    ↓
CNN Feature Extraction
    ├─ Conv Layer 1 (32 filters)
    ├─ Conv Layer 2 (64 filters)
    ├─ Conv Layer 3 (128 filters)
    └─ Conv Layer 4 (256 filters)
    ↓
RNN Sequence Modeling
    ├─ Bidirectional LSTM (128 units)
    └─ Bidirectional LSTM (64 units)
    ↓
CTC Decoder
    ↓
Predicted Text
```

**LayoutLM:**
```
Input: Image + Question
    ↓
Tesseract OCR (extract words + positions)
    ↓
LayoutLM Tokenizer (encode text + layout)
    ↓
Transformer Model (understand document structure)
    ↓
Answer Extraction
```

### Step 3: Confidence Scoring

Each detected word gets a confidence score:

- **0.9-1.0**: Excellent - Very clear text
- **0.8-0.9**: Good - Readable with minor issues
- **0.7-0.8**: Fair - Some uncertainty
- **0.5-0.7**: Poor - Difficult to read
- **<0.5**: Very Poor - Likely incorrect

## Using Visualizations in Your App

### Frontend Integration

```javascript
// Visualize detection
async function visualizeDetection(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    
    const response = await fetch(
        'http://localhost:8000/api/v1/visualization/detect',
        {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        }
    );
    
    const result = await response.json();
    
    if (result.success) {
        // Display visualization image
        document.getElementById('detection-viz').src = 
            result.data.visualizations.detection;
        
        // Show statistics
        console.log('Total words:', result.data.statistics.total_words);
        console.log('Avg confidence:', result.data.statistics.average_confidence);
        
        // Show word details
        result.data.word_details.forEach(word => {
            console.log(`${word.word}: ${word.confidence}`);
        });
    }
}

// Show preprocessing steps
async function showPreprocessing(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    
    const response = await fetch(
        'http://localhost:8000/api/v1/visualization/preprocessing',
        {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        }
    );
    
    const result = await response.json();
    
    if (result.success) {
        // Display each preprocessing step
        Object.entries(result.data.steps).forEach(([step, image]) => {
            const img = document.createElement('img');
            img.src = image;
            img.alt = result.data.step_descriptions[step];
            document.getElementById('preprocessing-steps').appendChild(img);
        });
    }
}
```

### HTML Example

```html
<div class="detection-container">
    <h2>Handwriting Detection</h2>
    
    <!-- Upload -->
    <input type="file" id="imageInput" accept="image/*">
    <button onclick="analyzeImage()">Analyze</button>
    
    <!-- Detection Visualization -->
    <div class="visualization">
        <h3>Detection Results</h3>
        <img id="detection-viz" alt="Detection visualization">
        
        <div class="statistics">
            <p>Total Words: <span id="total-words"></span></p>
            <p>Average Confidence: <span id="avg-confidence"></span></p>
            <p>High Confidence: <span id="high-conf"></span></p>
            <p>Low Confidence: <span id="low-conf"></span></p>
        </div>
    </div>
    
    <!-- Preprocessing Steps -->
    <div class="preprocessing">
        <h3>Preprocessing Steps</h3>
        <div id="preprocessing-steps" class="steps-grid"></div>
    </div>
    
    <!-- Confidence Chart -->
    <div class="chart">
        <h3>Confidence Scores</h3>
        <img id="confidence-chart" alt="Confidence chart">
    </div>
    
    <!-- Word Details -->
    <div class="word-details">
        <h3>Detected Words</h3>
        <table id="words-table">
            <thead>
                <tr>
                    <th>Position</th>
                    <th>Word</th>
                    <th>Confidence</th>
                    <th>Bounding Box</th>
                </tr>
            </thead>
            <tbody id="words-tbody"></tbody>
        </table>
    </div>
</div>
```

## Understanding the Results

### High Confidence Detection

When you see green boxes with high confidence (>80%):
- Text is clear and well-formed
- Good lighting and contrast
- Minimal noise or artifacts
- Model is very certain about the detection

### Low Confidence Detection

When you see red boxes with low confidence (<50%):
- Text may be unclear or smudged
- Poor lighting or contrast
- Handwriting is difficult to read
- Model is uncertain - manual review recommended

### Improving Detection Quality

1. **Better Image Quality**
   - Use good lighting
   - Avoid shadows
   - Keep camera steady
   - Use high resolution

2. **Preprocessing**
   - Crop to relevant area
   - Adjust contrast
   - Remove noise
   - Straighten image

3. **Training Data**
   - Add similar handwriting samples
   - Include difficult cases
   - Retrain model periodically

## Advanced Features

### Attention Visualization

See where the model focuses:

```python
from app.services.visualization_service import visualization_service

# Get attention weights from model
attention_weights = model.get_attention_weights(image)

# Visualize
heatmap = visualization_service.visualize_attention_map(
    image_path,
    attention_weights
)
```

### Custom Visualization

Create your own visualizations:

```python
from app.services.visualization_service import VisualizationService

viz = VisualizationService()

# Customize colors
viz.colors['high_confidence'] = (0, 255, 0)  # Green
viz.colors['low_confidence'] = (255, 0, 0)   # Red

# Create visualization
result = viz.visualize_ocr_detection(
    image_path,
    words,
    boxes,
    confidences
)
```

## Troubleshooting

### No Words Detected

**Possible causes:**
- Image is too dark or too bright
- Text is too small
- Image is blurry

**Solutions:**
- Adjust image brightness/contrast
- Use higher resolution image
- Ensure text is clearly visible

### Low Confidence Scores

**Possible causes:**
- Handwriting is unclear
- Poor image quality
- Model not trained on similar handwriting

**Solutions:**
- Improve image quality
- Add training data with similar handwriting
- Use LayoutLM for better understanding

### Incorrect Detections

**Possible causes:**
- Similar-looking characters (O vs 0, l vs 1)
- Overlapping text
- Unusual handwriting style

**Solutions:**
- Use context-aware models (LayoutLM)
- Add correction/validation step
- Train model with more diverse data

## API Reference

### POST /api/v1/visualization/detect
Visualize word detection with bounding boxes and confidence scores

### POST /api/v1/visualization/preprocessing
Show preprocessing steps

### POST /api/v1/visualization/characters
Show character-level segmentation

### POST /api/v1/visualization/confidence-chart
Create confidence score chart

## Next Steps

1. **Test with your prescriptions**: Upload real prescription images
2. **Analyze results**: Check confidence scores and detection quality
3. **Improve model**: Add training data for low-confidence detections
4. **Integrate in UI**: Add visualization to your frontend

## Resources

- OpenCV Documentation: https://docs.opencv.org/
- Tesseract OCR: https://github.com/tesseract-ocr/tesseract
- LayoutLM Paper: https://arxiv.org/abs/1912.13318
- Visualization Examples: See `frontend/visualization_demo.html`
