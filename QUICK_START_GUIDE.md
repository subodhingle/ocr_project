# Quick Start Guide

## Easiest Method (Recommended)

Just double-click: **`quick_start.bat`**

This will:
1. Create virtual environment (if needed)
2. Install all dependencies
3. Create .env file
4. Start the server

## Alternative: Manual Command

Open Command Prompt or PowerShell in this folder and run:

```bash
python install_and_run.py
```

## What Happens Next

The script will:
- ✅ Create a virtual environment
- ✅ Install FastAPI, SQLAlchemy, and all dependencies
- ✅ Set up configuration
- ✅ Start the server on http://localhost:8000

## Access the Application

Once running, open your browser:

- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Troubleshooting

### If you get "python not found"
Make sure Python 3.11+ is installed and added to PATH

### If installation fails
Try running as administrator:
```bash
python install_and_run.py
```

### If port 8000 is already in use
Edit `install_and_run.py` and change the port number in the last line

## Manual Installation (If Script Fails)

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy pydantic pydantic-settings python-jose passlib httpx python-multipart pytest

# Run server
python -m uvicorn app.main:app --reload
```

## Next Steps

1. ✅ Server is running
2. Visit http://localhost:8000/docs to see API documentation
3. Test the health endpoint
4. Start building your frontend or test with API clients

## Stop the Server

Press `Ctrl+C` in the terminal window
