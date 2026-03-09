# Test Admin Login
Write-Host "Testing Admin Login..." -ForegroundColor Cyan

$loginBody = @{
    username = "admin"
    password = "admin123"
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" -Method Post -Body $loginBody -ContentType "application/json"
    Write-Host "Admin login successful!" -ForegroundColor Green
    Write-Host "  Username: $($response.user.username)" -ForegroundColor Yellow
    Write-Host "  Role: $($response.user.role)" -ForegroundColor Yellow
    Write-Host "  Token: $($response.access_token.Substring(0, 50))..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Admin dashboard is ready at: http://localhost:3000/admin.html" -ForegroundColor Cyan
    
} catch {
    Write-Host "Login failed: $($_.Exception.Message)" -ForegroundColor Red
}
