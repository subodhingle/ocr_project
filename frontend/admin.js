const API_URL = 'http://127.0.0.1:8000';

// Check authentication
const token = localStorage.getItem('token');
const userRole = localStorage.getItem('userRole');

if (!token) {
    window.location.href = 'index.html';
}

// Check if user is admin
if (userRole !== 'ADMIN') {
    alert('Access denied. Admin privileges required.');
    window.location.href = 'dashboard.html';
}

// Set admin name
const username = localStorage.getItem('username') || 'Admin';
document.getElementById('adminName').textContent = username;

// Logout function
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    localStorage.removeItem('userRole');
    window.location.href = 'index.html';
}

// Switch tabs
function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.admin-tab').forEach(tab => {
        tab.classList.remove('active');
    });
    event.target.classList.add('active');
    
    // Update sections
    document.querySelectorAll('.admin-section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(`${tabName}-section`).classList.add('active');
    
    // Load data for the selected tab
    switch(tabName) {
        case 'overview':
            loadOverview();
            break;
        case 'users':
            loadUsers();
            break;
        case 'patients':
            loadPatients();
            break;
        case 'prescriptions':
            loadPrescriptions();
            break;
        case 'medicines':
            loadMedicines();
            break;
    }
}

// Load overview statistics
async function loadOverview() {
    try {
        const headers = { 'Authorization': `Bearer ${token}` };
        
        const [users, patients, prescriptions] = await Promise.all([
            fetch(`${API_URL}/api/v1/auth/users`, { headers }).then(r => r.json()),
            fetch(`${API_URL}/api/v1/patients/`, { headers }).then(r => r.json()),
            fetch(`${API_URL}/api/v1/prescriptions/`, { headers }).then(r => r.json())
        ]);
        
        document.getElementById('totalUsers').textContent = users.length || 0;
        document.getElementById('totalPatients').textContent = patients.length || 0;
        document.getElementById('totalPrescriptions').textContent = prescriptions.length || 0;
        document.getElementById('needsReview').textContent = 
            prescriptions.filter(p => p.needs_review).length || 0;
            
    } catch (error) {
        console.error('Error loading overview:', error);
    }
}

// Load users
async function loadUsers() {
    try {
        const response = await fetch(`${API_URL}/api/v1/auth/users`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const users = await response.json();
            displayUsers(users);
        } else {
            console.error('Failed to load users');
        }
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

function displayUsers(users) {
    const tbody = document.getElementById('users-tbody');
    tbody.innerHTML = users.map(user => `
        <tr>
            <td>${user.id}</td>
            <td>${user.username}</td>
            <td>${user.email || 'N/A'}</td>
            <td>${user.full_name || 'N/A'}</td>
            <td><span class="badge badge-success">${user.role}</span></td>
            <td>${user.region || 'N/A'}</td>
            <td>
                <button class="action-btn btn-view" onclick="viewUser(${user.id})">View</button>
                <button class="action-btn btn-delete" onclick="deleteUser(${user.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Load patients
async function loadPatients() {
    try {
        const response = await fetch(`${API_URL}/api/v1/patients/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const patients = await response.json();
            displayPatients(patients);
        }
    } catch (error) {
        console.error('Error loading patients:', error);
    }
}

function displayPatients(patients) {
    const tbody = document.getElementById('patients-tbody');
    tbody.innerHTML = patients.map(patient => `
        <tr>
            <td>${patient.id}</td>
            <td>${patient.patient_id}</td>
            <td>${patient.name}</td>
            <td>${patient.age}</td>
            <td>${patient.gender}</td>
            <td>${patient.phone || 'N/A'}</td>
            <td>${patient.address || 'N/A'}</td>
            <td>
                <button class="action-btn btn-view" onclick="viewPatient(${patient.id})">View</button>
                <button class="action-btn btn-delete" onclick="deletePatient(${patient.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Load prescriptions
async function loadPrescriptions() {
    try {
        const response = await fetch(`${API_URL}/api/v1/prescriptions/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const prescriptions = await response.json();
            displayPrescriptions(prescriptions);
        }
    } catch (error) {
        console.error('Error loading prescriptions:', error);
    }
}

function displayPrescriptions(prescriptions) {
    const tbody = document.getElementById('prescriptions-tbody');
    tbody.innerHTML = prescriptions.map(p => `
        <tr>
            <td>${p.id}</td>
            <td>${p.patient_id}</td>
            <td>${p.asha_worker_id}</td>
            <td><span class="badge ${getBadgeClass(p.sync_status)}">${p.sync_status}</span></td>
            <td>${p.needs_review ? '<span class="badge badge-warning">Yes</span>' : '<span class="badge badge-success">No</span>'}</td>
            <td>${p.medicines ? p.medicines.length : 0}</td>
            <td>${new Date(p.created_at).toLocaleString()}</td>
            <td>
                <button class="action-btn btn-view" onclick="viewPrescription(${p.id})">View</button>
                <button class="action-btn btn-delete" onclick="deletePrescription(${p.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Load medicines
async function loadMedicines() {
    try {
        const response = await fetch(`${API_URL}/api/v1/medicines/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const medicines = await response.json();
            displayMedicines(medicines);
        }
    } catch (error) {
        console.error('Error loading medicines:', error);
    }
}

function displayMedicines(medicines) {
    const tbody = document.getElementById('medicines-tbody');
    tbody.innerHTML = medicines.map(med => `
        <tr>
            <td>${med.id}</td>
            <td>${med.name}</td>
            <td>${med.dosage || 'N/A'}</td>
            <td>${med.frequency || 'N/A'}</td>
            <td>${med.duration || 'N/A'}</td>
            <td>${med.instructions || 'N/A'}</td>
        </tr>
    `).join('');
}

// View details functions
async function viewUser(userId) {
    try {
        const response = await fetch(`${API_URL}/api/v1/auth/users/${userId}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const user = await response.json();
            showModal('User Details', `
                <p><strong>ID:</strong> ${user.id}</p>
                <p><strong>Username:</strong> ${user.username}</p>
                <p><strong>Email:</strong> ${user.email || 'N/A'}</p>
                <p><strong>Full Name:</strong> ${user.full_name || 'N/A'}</p>
                <p><strong>Role:</strong> ${user.role}</p>
                <p><strong>Phone:</strong> ${user.phone || 'N/A'}</p>
                <p><strong>Region:</strong> ${user.region || 'N/A'}</p>
                <p><strong>Created:</strong> ${new Date(user.created_at).toLocaleString()}</p>
            `);
        }
    } catch (error) {
        alert('Error loading user details');
    }
}

async function viewPatient(patientId) {
    try {
        const response = await fetch(`${API_URL}/api/v1/patients/${patientId}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const patient = await response.json();
            showModal('Patient Details', `
                <p><strong>ID:</strong> ${patient.id}</p>
                <p><strong>Patient ID:</strong> ${patient.patient_id}</p>
                <p><strong>Name:</strong> ${patient.name}</p>
                <p><strong>Age:</strong> ${patient.age}</p>
                <p><strong>Gender:</strong> ${patient.gender}</p>
                <p><strong>Phone:</strong> ${patient.phone || 'N/A'}</p>
                <p><strong>Address:</strong> ${patient.address || 'N/A'}</p>
                <p><strong>Created:</strong> ${new Date(patient.created_at).toLocaleString()}</p>
            `);
        }
    } catch (error) {
        alert('Error loading patient details');
    }
}

async function viewPrescription(prescriptionId) {
    try {
        const response = await fetch(`${API_URL}/api/v1/prescriptions/${prescriptionId}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const p = await response.json();
            const medicinesHtml = p.medicines && p.medicines.length > 0 ? 
                p.medicines.map((m, idx) => `
                    <div style="background: #f5f5f5; padding: 10px; margin: 5px 0; border-radius: 5px;">
                        <strong>${idx + 1}. ${m.name}</strong><br>
                        Dosage: ${m.dosage || 'N/A'}<br>
                        Frequency: ${m.frequency || 'N/A'}<br>
                        Duration: ${m.duration || 'N/A'}
                    </div>
                `).join('') : '<p>No medicines extracted</p>';
            
            showModal('Prescription Details', `
                <p><strong>ID:</strong> ${p.id}</p>
                <p><strong>Patient ID:</strong> ${p.patient_id}</p>
                <p><strong>Worker ID:</strong> ${p.asha_worker_id}</p>
                <p><strong>Status:</strong> ${p.sync_status}</p>
                <p><strong>Needs Review:</strong> ${p.needs_review ? 'Yes' : 'No'}</p>
                <p><strong>Created:</strong> ${new Date(p.created_at).toLocaleString()}</p>
                ${p.raw_ocr_text ? `
                    <div style="margin-top: 15px;">
                        <strong>OCR Text:</strong>
                        <pre style="background: #f5f5f5; padding: 10px; border-radius: 5px; white-space: pre-wrap;">${p.raw_ocr_text}</pre>
                    </div>
                ` : ''}
                <div style="margin-top: 15px;">
                    <strong>Extracted Medicines:</strong>
                    ${medicinesHtml}
                </div>
            `);
        }
    } catch (error) {
        alert('Error loading prescription details');
    }
}

// Delete functions
async function deleteUser(userId) {
    if (!confirm('Are you sure you want to delete this user?')) return;
    
    try {
        const response = await fetch(`${API_URL}/api/v1/auth/users/${userId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            alert('User deleted successfully');
            loadUsers();
        } else {
            alert('Failed to delete user');
        }
    } catch (error) {
        alert('Error deleting user');
    }
}

async function deletePatient(patientId) {
    if (!confirm('Are you sure you want to delete this patient?')) return;
    
    try {
        const response = await fetch(`${API_URL}/api/v1/patients/${patientId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            alert('Patient deleted successfully');
            loadPatients();
        } else {
            alert('Failed to delete patient');
        }
    } catch (error) {
        alert('Error deleting patient');
    }
}

async function deletePrescription(prescriptionId) {
    if (!confirm('Are you sure you want to delete this prescription?')) return;
    
    try {
        const response = await fetch(`${API_URL}/api/v1/prescriptions/${prescriptionId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            alert('Prescription deleted successfully');
            loadPrescriptions();
        } else {
            alert('Failed to delete prescription');
        }
    } catch (error) {
        alert('Error deleting prescription');
    }
}

// Modal functions
function showModal(title, content) {
    document.getElementById('modalTitle').textContent = title;
    document.getElementById('modalBody').innerHTML = content;
    document.getElementById('detailModal').classList.add('show');
}

function closeModal() {
    document.getElementById('detailModal').classList.remove('show');
}

// Filter table
function filterTable(tableId, searchValue) {
    const table = document.getElementById(tableId);
    const rows = table.getElementsByTagName('tr');
    
    for (let i = 1; i < rows.length; i++) {
        const row = rows[i];
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(searchValue.toLowerCase()) ? '' : 'none';
    }
}

// Badge helper
function getBadgeClass(status) {
    switch(status) {
        case 'SYNCED': return 'badge-success';
        case 'PENDING': return 'badge-warning';
        case 'FAILED': return 'badge-danger';
        default: return 'badge-warning';
    }
}

// Load overview on page load
loadOverview();
