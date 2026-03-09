const API_URL = 'http://127.0.0.1:8000';

// Check authentication
const token = localStorage.getItem('token');
if (!token) {
    window.location.href = 'index.html';
}

// Set username and avatar
const username = localStorage.getItem('username') || 'User';
document.getElementById('username').textContent = username;
document.getElementById('avatar').textContent = username.charAt(0).toUpperCase();

// Logout function
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    window.location.href = 'index.html';
}

// Create default patient
async function createDefaultPatient() {
    try {
        const response = await fetch(`${API_URL}/api/v1/patients/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: `PAT-${Date.now()}`,
                name: 'Test Patient',
                age: 30,
                gender: 'OTHER',
                phone: '1234567890',
                address: 'Test Address'
            })
        });

        if (response.ok) {
            const patient = await response.json();
            alert(`Patient created successfully! ID: ${patient.id}`);
            localStorage.setItem('defaultPatientId', patient.id);
        } else {
            const error = await response.json();
            alert('Failed to create patient: ' + (error.detail || 'Unknown error'));
        }
    } catch (error) {
        alert('Connection error: ' + error.message);
    }
}

// Upload prescription
async function uploadPrescription(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Check if we have a patient ID
    let patientId = localStorage.getItem('defaultPatientId');
    
    if (!patientId) {
        alert('Please create a test patient first by clicking the "Create Test Patient First" button!');
        return;
    }

    const formData = new FormData();
    formData.append('image', file);
    formData.append('patient_id', patientId);

    try {
        const response = await fetch(`${API_URL}/api/v1/prescriptions/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });

        if (response.ok) {
            alert('Prescription uploaded successfully!');
            loadPrescriptions();
        } else {
            const error = await response.json();
            alert('Upload failed: ' + (error.detail || 'Unknown error'));
        }
    } catch (error) {
        alert('Connection error: ' + error.message);
    }
}

// Load prescriptions
async function loadPrescriptions() {
    try {
        const response = await fetch(`${API_URL}/api/v1/prescriptions/`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            const prescriptions = await response.json();
            displayPrescriptions(prescriptions);
            updateStats(prescriptions);
        } else if (response.status === 401) {
            logout();
        }
    } catch (error) {
        console.error('Error loading prescriptions:', error);
    }
}

// Display prescriptions
function displayPrescriptions(prescriptions) {
    const container = document.getElementById('prescriptionsList');
    
    if (prescriptions.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">No prescriptions yet. Upload your first prescription above!</p>';
        return;
    }

    container.innerHTML = prescriptions.map(p => `
        <div class="prescription-item" onclick="togglePrescriptionDetails(${p.id})">
            <div class="prescription-header">
                <div>
                    <strong>Prescription #${p.id}</strong>
                    <p style="color: #666; font-size: 14px; margin-top: 5px;">
                        ${new Date(p.created_at).toLocaleDateString()}
                    </p>
                </div>
                <span class="badge ${getBadgeClass(p.sync_status)}">
                    ${p.sync_status}
                </span>
            </div>
            <div>
                ${p.needs_review ? '<span class="badge badge-warning">Needs Review</span>' : '<span class="badge badge-success">Verified</span>'}
                <p style="margin-top: 10px; color: #666;">
                    Patient ID: ${p.patient_id}
                </p>
                ${p.medicines && p.medicines.length > 0 ? `
                    <p style="margin-top: 5px; color: #4CAF50; font-weight: 500;">
                        ${p.medicines.length} medicine(s) extracted
                    </p>
                ` : ''}
            </div>
            <div id="details-${p.id}" style="display: none; margin-top: 15px; padding-top: 15px; border-top: 1px solid #eee;">
                ${p.raw_ocr_text ? `
                    <div style="margin-bottom: 15px;">
                        <strong style="color: #333;">OCR Extracted Text:</strong>
                        <pre style="background: #f5f5f5; padding: 10px; border-radius: 5px; margin-top: 5px; white-space: pre-wrap; font-size: 12px;">${p.raw_ocr_text}</pre>
                    </div>
                ` : ''}
                ${p.medicines && p.medicines.length > 0 ? `
                    <div>
                        <strong style="color: #333;">Extracted Medicines:</strong>
                        <div style="margin-top: 10px;">
                            ${p.medicines.map((m, idx) => `
                                <div style="background: #f9f9f9; padding: 10px; border-radius: 5px; margin-bottom: 8px;">
                                    <div style="font-weight: 500; color: #333;">${idx + 1}. ${m.name}</div>
                                    ${m.dosage ? `<div style="font-size: 13px; color: #666; margin-top: 3px;">Dosage: ${m.dosage}</div>` : ''}
                                    ${m.frequency ? `<div style="font-size: 13px; color: #666;">Frequency: ${m.frequency}</div>` : ''}
                                    ${m.duration ? `<div style="font-size: 13px; color: #666;">Duration: ${m.duration}</div>` : ''}
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : '<p style="color: #999;">No medicines extracted</p>'}
            </div>
        </div>
    `).join('');
}

// Get badge class based on status
function getBadgeClass(status) {
    switch(status) {
        case 'SYNCED': return 'badge-success';
        case 'PENDING': return 'badge-warning';
        case 'FAILED': return 'badge-danger';
        default: return 'badge-warning';
    }
}

// Update statistics
function updateStats(prescriptions) {
    document.getElementById('totalPrescriptions').textContent = prescriptions.length;
    document.getElementById('pendingReview').textContent = 
        prescriptions.filter(p => p.needs_review).length;
    
    const today = new Date().toDateString();
    document.getElementById('syncedToday').textContent = 
        prescriptions.filter(p => 
            p.sync_status === 'SYNCED' && 
            new Date(p.synced_at).toDateString() === today
        ).length;
}

// Load prescriptions on page load
loadPrescriptions();

// Refresh every 30 seconds
setInterval(loadPrescriptions, 30000);


// Toggle prescription details
function togglePrescriptionDetails(prescriptionId) {
    const detailsDiv = document.getElementById(`details-${prescriptionId}`);
    if (detailsDiv) {
        detailsDiv.style.display = detailsDiv.style.display === 'none' ? 'block' : 'none';
    }
}
