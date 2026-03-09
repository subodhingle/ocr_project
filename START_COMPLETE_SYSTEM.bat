@echo off
echo ========================================
echo AI-Powered Prescription Digitizer System
echo ========================================
echo.

echo [1/5] Checking Python environment...
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    pause
    exit /b 1
)
echo ✓ Virtual environment found

echo.
echo [2/5] Checking medicine database...
if not exist "A_Z_medicines_dataset_of_India.csv" (
    echo WARNING: Medicine database not found!
    echo The system will work but medicine validation will be limited.
) else (
    echo ✓ Medicine database found
)

echo.
echo [3/5] Creating admin user...
venv\Scripts\python.exe create_admin.py
if errorlevel 1 (
    echo Note: Admin may already exist
)

echo.
echo [4/5] Starting Backend Server...
start "Backend Server" cmd /k "venv\Scripts\python.exe -m uvicorn app.main:app --reload"
timeout /t 3 /nobreak >nul

echo.
echo [5/5] Starting Frontend Server...
start "Frontend Server" cmd /k "python -m http.server 3000 --directory frontend"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo System Started Successfully!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Login Credentials:
echo.
echo ADMIN:
echo   Username: admin
echo   Password: admin123
echo   URL: http://localhost:3000/admin.html
echo.
echo TEST USER:
echo   Username: testuser
echo   Password: password123
echo   URL: http://localhost:3000/dashboard.html
echo.
echo Press any key to open the application...
pause >nul
start http://localhost:3000/index.html
