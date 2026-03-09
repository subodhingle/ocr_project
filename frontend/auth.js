const API_URL = 'http://127.0.0.1:8000';

// Tab switching
function showLogin() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('registerForm').style.display = 'none';
    document.querySelectorAll('.tab')[0].classList.add('active');
    document.querySelectorAll('.tab')[1].classList.remove('active');
}

function showRegister() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'block';
    document.querySelectorAll('.tab')[0].classList.remove('active');
    document.querySelectorAll('.tab')[1].classList.add('active');
}

// Show error message
function showError(elementId, message) {
    const errorEl = document.getElementById(elementId);
    errorEl.textContent = message;
    errorEl.classList.add('show');
    setTimeout(() => errorEl.classList.remove('show'), 5000);
}

// Login form handler
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_URL}/api/v1/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });
        
        if (response.ok) {
            const data = await response.json();
            localStorage.setItem('token', data.access_token);
            localStorage.setItem('username', data.user.username);
            localStorage.setItem('userRole', data.user.role);
            
            // Redirect based on role
            if (data.user.role === 'ADMIN') {
                window.location.href = 'admin.html';
            } else {
                window.location.href = 'dashboard.html';
            }
        } else {
            const error = await response.json();
            showError('loginError', error.detail || 'Login failed');
        }
    } catch (error) {
        showError('loginError', 'Connection error. Make sure the backend is running on http://localhost:8000');
    }
});

// Register form handler
document.getElementById('registerForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const password = document.getElementById('regPassword').value;
    const role = document.getElementById('regRole').value;
    const region = document.getElementById('regRegion').value;
    
    try {
        const response = await fetch(`${API_URL}/api/v1/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username,
                email,
                password,
                role,
                region: region || null
            })
        });
        
        if (response.ok) {
            alert('Registration successful! Please login.');
            showLogin();
            document.getElementById('registerForm').reset();
        } else {
            const error = await response.json();
            showError('registerError', error.detail || 'Registration failed');
        }
    } catch (error) {
        showError('registerError', 'Connection error. Make sure the backend is running on http://localhost:8000');
    }
});

// Check if already logged in
if (localStorage.getItem('token') && window.location.pathname.includes('index.html')) {
    const userRole = localStorage.getItem('userRole');
    if (userRole === 'ADMIN') {
        window.location.href = 'admin.html';
    } else {
        window.location.href = 'dashboard.html';
    }
}
