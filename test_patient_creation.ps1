# Test Patient Creation
Write-Host "Testing Patient Creation API..." -ForegroundColor Cyan

# First, login to get token
$loginBody = @{
    username = "testuser"
    password = "password123"
} | ConvertTo-Json

try {
    $loginResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" -Method Post -Body $loginBody -ContentType "application/json"
    $token = $loginResponse.access_token
    Write-Host "✓ Login successful" -ForegroundColor Green
    
    # Create a test patient
    $patientBody = @{
        patient_id = "PAT-TEST-$(Get-Date -Format 'yyyyMMddHHmmss')"
        name = "Test Patient"
        age = 30
        gender = "OTHER"
        phone = "1234567890"
        address = "Test Address"
    } | ConvertTo-Json
    
    $headers = @{
        "Authorization" = "Bearer $token"
        "Content-Type" = "application/json"
    }
    
    $patientResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/patients/" -Method Post -Body $patientBody -Headers $headers
    Write-Host "✓ Patient created successfully!" -ForegroundColor Green
    Write-Host "  Patient ID: $($patientResponse.id)" -ForegroundColor Yellow
    Write-Host "  Patient Name: $($patientResponse.name)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "You can now use Patient ID: $($patientResponse.id) to upload prescriptions" -ForegroundColor Cyan
    
} catch {
    Write-Host "✗ Error: $($_.Exception.Message)" -ForegroundColor Red
}
