# Installation Troubleshooting Guide

## Common Installation Issues on Windows

### Issue 1: psycopg2-binary Build Error (Python 3.13)

**Error Message:**
```
error LNK2001: unresolved external symbol _PyInterpreterState_Get
ERROR: Failed building wheel for psycopg2-binary
```

**Solution:**
We've already fixed this in the requirements.txt by using `psycopg[binary]` version 3.x instead of `psycopg2-binary`. Just run:

```powershell
pip install -r requirements.txt
```

If you still have issues, try:
```powershell
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### Issue 2: Microsoft Visual C++ Build Tools Missing

**Error Message:**
```
error: Microsoft Visual C++ 14.0 or greater is required
```

**Solution:**
Install Microsoft C++ Build Tools:
1. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install "Desktop development with C++"
3. Restart your terminal
4. Run `pip install -r requirements.txt` again

**Alternative:** Use pre-built wheels by ensuring you have the latest pip:
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Issue 3: Execution Policy Error (PowerShell)

**Error Message:**
```
cannot be loaded because running scripts is disabled on this system
```

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue 4: Python Version Compatibility

**Error Message:**
```
Requires Python >=3.11, <4.0
```

**Solution:**
Make sure you have Python 3.11 or 3.12 installed. Check your version:
```powershell
python --version
```

If you have multiple Python versions, use the specific version:
```powershell
py -3.11 -m venv venv
```

### Issue 5: Cryptography Package Build Error

**Error Message:**
```
error: can't find Rust compiler
```

**Solution:**
Install pre-built wheel:
```powershell
pip install --upgrade pip
pip install cryptography --only-binary :all:
pip install -r requirements.txt
```

## Alternative: Use Docker (Recommended for Windows)

If you continue having installation issues, use Docker instead:

1. Install Docker Desktop for Windows
2. Run:
   ```powershell
   docker-compose up -d
   ```

This avoids all Python dependency compilation issues!

## Minimal Installation (For Testing Only)

If you just want to test the API structure without database:

```powershell
pip install fastapi uvicorn pydantic pydantic-settings
```

Then comment out database-related imports in `app/main.py` temporarily.

## Getting Help

If none of these solutions work:

1. Check your Python version: `python --version`
2. Check your pip version: `pip --version`
3. Try creating a fresh virtual environment:
   ```powershell
   rmdir /s venv
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. If still failing, share the full error message for specific help.
