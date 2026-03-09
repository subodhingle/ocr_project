# Quick Setup Guide for Windows

## Step 1: Install Python Dependencies

```powershell
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run this first:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Set Up Environment Variables

```powershell
# Copy the example environment file
copy .env.example .env

# Edit .env file with your actual configuration
# You can use notepad or any text editor:
notepad .env
```

**Important**: Update these values in `.env`:
- `JWT_SECRET_KEY` - Use a strong random string
- `DATABASE_URL` - Your PostgreSQL connection string
- `SARVOME_API_TOKEN` - Your OCR API token

## Step 3: Run the Application

```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Run the FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

## Step 4: Test the API

Open your browser and go to:
```
http://localhost:8000/health
```

You should see:
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

## Common Issues

### Issue: "poetry not found"
**Solution**: Use pip instead. Follow the steps above.

### Issue: "Cannot activate virtual environment"
**Solution**: Run this command first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: "Module not found"
**Solution**: Make sure virtual environment is activated and dependencies are installed:
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Issue: "Database connection error"
**Solution**: Make sure PostgreSQL is running and the DATABASE_URL in .env is correct.

## Next Steps

1. Set up PostgreSQL database
2. Run database migrations (once models are complete)
3. Test API endpoints using the interactive docs at `/docs`
4. Configure OCR service credentials
5. Deploy to production

## Development Commands

```powershell
# Run tests
pytest

# Run tests with coverage
pytest --cov=app --cov-report=html

# Check code style
black app tests

# Run linter
ruff check app tests
```
