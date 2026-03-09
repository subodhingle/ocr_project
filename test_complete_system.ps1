# Complete System Test
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Testing Complete System Integration" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8000"
$testsPassed = 0
$testsFailed = 0

# Test 1: Health Check
Write-Host "[1/7] Testing Backend Health..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health"
    if ($health.status -eq "healthy") {
        Write-Host "  ✓ Backend is healthy" -ForegroundColor Green
        $testsPassed++
    }
} catch {
    Write-Host "  ✗ Backend health check failed" -ForegroundColor Red
    $testsFailed++
}

# Test 2: Admin Login
Write-Host "[2/7] Testing Admin Login..." -ForegroundColor Yellow
try {
    $loginBody = @{
        username = "admin"
        password = "admin123"
    } | ConvertTo-Json
    
    $loginResponse = Invoke-RestMethod -Uri "$baseUrl/api/v1/auth/login" -Method Post -Body $loginBody -ContentType "application/json"
    $adminToken = $loginResponse.access_token
    
    if ($adminToken) {
        Write-Host "  ✓ Admin login successful" -ForegroundColor Green
        Write-Host "    Role: $($loginResponse.user.role)" -ForegroundColor Gray
        $testsPassed++
    }
} catch {
    Write-Host "  ✗ Admin login failed" -ForegroundColor Red
    $testsFailed++
}

# Test 3: Medicine Database
Write-Host "[3/7] Testing Medicine Database..." -ForegroundColor Yellow
try {
    $headers = @{
        "Authorization" = "Bearer $adminToken"
    }
    
    $medicines = Invoke-RestMethod -Uri "$baseUrl/api/v1/medicines/search?q=paracetamol&limit=5" -Headers $headers
    
    if ($medicines.Count -gt 0) {
        Write-Host "  ✓ Medicine database loaded" -ForegroundColor Green
        Write-Host "    Found $($medicines.Count) medicines matching 'paracetamol'" -ForegroundColor Gray
        $testsPassed++
    }
} catch {
    Write-Host "  ✗ Medicine database test failed" -ForegroundColor Red
    $testsFailed++
}

# Test 4: Medicine Validation
Write-Host "[4/7] Testing Medicine Validation..." -ForegroundColor Yellow
try {
    $validation = Invoke-RestMethod -Uri "$baseUrl/api/v1/medicines/validate/Amoxicilin" -Headers $headers
    
    if ($validation.valid) {
        Write-Host "  ✓ Medicine validation working" -ForegroundColor Green
        Write-Host "    'Amoxicilin' corrected to '$($validation.corrected_name)'" -ForegroundColor Gray
        $testsPassed++
    }
} catch {
    Write-Host "  ✗ Medicine validation failed" -ForegroundColor Red
    $testsFailed++
}

# Test 5: Create Patient
Write-Host "[5/7] Testing Patient Creation..." -ForegroundColor Yellow
try {
    $patientBody = @{
        patient_id = "TEST-$(Get-Date -Format 'yyyyMMddHHmmss')"
        name = "Test Patient"
        age = 30
        gender = "OTHER"
        phone = "1234567890"
        address = "Test Address"
    } | ConvertTo-Json
    
    $patient = Invoke-RestMethod -Uri "$baseUrl/api/v1/patients/" -Method Post -Body $patientBody -Headers $headers -ContentType "application/json"
    $patientId = $patient.id
    
    if ($patientId) {
        Write-Host "  ✓ Patient created successfully" -ForegroundColor Green
        Write-Host "    Patient ID: $patientId" -ForegroundColor Gray
        $testsPassed++
    }
} catch {
    Write-Host "  ✗ Patient creation failed" -ForegroundColor Red
    $testsFailed++
}

# Test 6: List Patients
Write-Host "[6/7] Testing Patient Listing..." -ForegroundColor Yellow
try {
    $patients = Invoke-RestMethod -Uri "$baseUrl/api/v1/patients/" -Headers $headers
    
    if ($patients.Count -gt 0) {
        Write-Host "  ✓ Patient listing working" -ForegroundColor Green
        Write-Host "    Total patients: $($patients.Count)" -ForegroundColor Gray
        $testsPassed++
    }
} catch {
    Write-Host "  ✗ Patient listing failed" -ForegroundColor Red
    $testsFailed++
}

# Test 7: List Prescriptions
Write-Host "[7/7] Testing Prescription Listing..." -ForegroundColor Yellow
try {
    $prescriptions = Invoke-RestMethod -Uri "$baseUrl/api/v1/prescriptions/" -Headers $headers
    
    Write-Host "  ✓ Prescription listing working" -ForegroundColor Green
    Write-Host "    Total prescriptions: $($prescriptions.Count)" -ForegroundColor Gray
    $testsPassed++
} catch {
    Write-Host "  ✗ Prescription listing failed" -ForegroundColor Red
    $testsFailed++
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Tests Passed: $testsPassed" -ForegroundColor Green
Write-Host "Tests Failed: $testsFailed" -ForegroundColor Red
Write-Host ""

if ($testsFailed -eq 0) {
    Write-Host "✓ All systems operational!" -ForegroundColor Green
    Write-Host ""
    Write-Host "System URLs:" -ForegroundColor Cyan
    Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
    Write-Host "  Admin:    http://localhost:3000/admin.html" -ForegroundColor White
    Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
} else {
    Write-Host "✗ Some tests failed. Please check the errors above." -ForegroundColor Red
}
