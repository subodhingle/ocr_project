# Test API Registration
$body = @{
    username = "testuser"
    email = "test@example.com"
    password = "password123"
    role = "ASHA_WORKER"
    region = "Test Region"
} | ConvertTo-Json

Write-Host "Testing Registration API..."
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/register" -Method Post -Body $body -ContentType "application/json"
    Write-Host "✅ Registration successful!" -ForegroundColor Green
    Write-Host $response | ConvertTo-Json
} catch {
    Write-Host "❌ Registration failed:" -ForegroundColor Red
    Write-Host $_.Exception.Message
}
