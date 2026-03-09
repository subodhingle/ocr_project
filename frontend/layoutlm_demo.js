const API_URL = 'http://127.0.0.1:8000';

// Check authentication
const token = localStorage.getItem('token');
if (!token) {
    window.location.href = 'index.html';
}

async function analyzePrescription(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Show processing indicator
    document.getElementById('processingIndicator').classList.add('active');
    document.getElementById('resultsContainer').style.display = 'none';

    const formData = new FormData();
    formData.append('image', file);

    try {
        const response = await fetch(`${API_URL}/api/v1/visualization/analyze`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });

        if (response.ok) {
            const result = await response.json();
            displayResults(result);
        } else {
            const error = await response.json();
            alert('Analysis failed: ' + (error.detail || 'Unknown error'));
        }
    } catch (error) {
        alert('Connection error: ' + error.message);
    } finally {
        document.getElementById('processingIndicator').classList.remove('active');
    }
}

function displayResults(result) {
    // Show results container
    document.getElementById('resultsContainer').style.display = 'block';

    // Update statistics
    document.getElementById('processingTime').textContent = result.processing_time.toFixed(2) + 's';
    document.getElementById('wordCount').textContent = result.statistics.total_words;
    document.getElementById('modelUsed').textContent = result.model_used.toUpperCase();
    
    // Count extracted fields
    const extractedData = result.models_results?.layoutlm?.extracted_data || {};
    const fieldsCount = Object.values(extractedData).filter(v => v && v.trim()).length;
    document.getElementById('fieldsExtracted').textContent = fieldsCount;

    // Display visualizations
    if (result.visualizations.layoutlm_extraction) {
        document.getElementById('layoutlmViz').src = result.visualizations.layoutlm_extraction;
    }

    if (result.visualizations.ocr_detection) {
        document.getElementById('ocrViz').src = result.visualizations.ocr_detection;
    }

    if (result.visualizations.character_segmentation) {
        document.getElementById('charSegViz').src = result.visualizations.character_segmentation;
    }

    // Display extracted data
    displayExtractedData(extractedData);

    // Display preprocessing steps
    displayPreprocessingSteps(result.visualizations.preprocessing);

    // Display raw text
    document.getElementById('rawText').textContent = result.extracted_text || 'No text extracted';

    // Scroll to results
    document.getElementById('resultsContainer').scrollIntoView({ behavior: 'smooth' });
}

function displayExtractedData(data) {
    const container = document.getElementById('extractedData');
    
    if (!data || Object.keys(data).length === 0) {
        container.innerHTML = '<p style="color: #999;">No structured data extracted</p>';
        return;
    }

    const fieldLabels = {
        'patient_name': '👤 Patient Name',
        'doctor_name': '👨‍⚕️ Doctor Name',
        'date': '📅 Date',
        'medicines': '💊 Medicines',
        'dosage': '💉 Dosage',
        'frequency': '⏰ Frequency',
        'duration': '📆 Duration',
        'diagnosis': '🔬 Diagnosis',
        'instructions': '📝 Instructions'
    };

    let html = '';
    for (const [key, value] of Object.entries(data)) {
        if (value && value.trim()) {
            const label = fieldLabels[key] || key.replace('_', ' ').toUpperCase();
            html += `
                <div class="data-field">
                    <strong>${label}:</strong>
                    <span>${value}</span>
                </div>
            `;
        }
    }

    container.innerHTML = html || '<p style="color: #999;">No data available</p>';
}

function displayPreprocessingSteps(steps) {
    const container = document.getElementById('preprocessingSteps');
    
    if (!steps || Object.keys(steps).length === 0) {
        container.innerHTML = '<p style="color: #999;">No preprocessing steps available</p>';
        return;
    }

    const stepLabels = {
        '1_original': 'Original Image',
        '2_grayscale': 'Grayscale Conversion',
        '3_denoised': 'Noise Removal',
        '4_threshold': 'Thresholding',
        '5_morphology': 'Morphological Operations',
        '6_edges': 'Edge Detection'
    };

    let html = '';
    for (const [key, imageData] of Object.entries(steps)) {
        const label = stepLabels[key] || key;
        html += `
            <div class="step-card">
                <h4>${label}</h4>
                <img src="${imageData}" alt="${label}">
            </div>
        `;
    }

    container.innerHTML = html;
}

// Add link to dashboard
function addDemoLinkToDashboard() {
    // This will be called from dashboard.html
    const nav = document.querySelector('.nav');
    if (nav) {
        const demoLink = document.createElement('a');
        demoLink.href = 'layoutlm_demo.html';
        demoLink.textContent = '🤖 LayoutLM Demo';
        demoLink.style.cssText = 'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 10px 20px; border-radius: 5px; text-decoration: none; margin-left: 10px;';
        nav.appendChild(demoLink);
    }
}
