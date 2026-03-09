# 🚀 Quick Start Guide

## Start the Complete Application

### Step 1: Start the Backend

Open a terminal and run:

```bash
python -m uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### Step 2: Start the Frontend

**Option A: Direct Browser Access (Easiest)**

1. Navigate to the `frontend` folder
2. Double-click `index.html`
3. Your default browser will open the app

**Option B: Local Server (Recommended)**

Open a NEW terminal and run:

```bash
cd frontend
python -m http.server 3000
```

Then visit: **http://localhost:3000**

## 🎯 Access Points

Once both are running:

- **Frontend (Login)**: http://localhost:3000 (or open `frontend/index.html`)
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📝 First Time Setup

1. **Register a User**
   - Open the frontend
   - Click "Register" tab
   - Create an account (use role: ASHA_WORKER for testing)

2. **Login**
   - Use your credentials to login
   - You'll see the dashboard

3. **Test the System**
   - Try uploading a prescription image
   - View the statistics
   - Check the API docs at http://localhost:8000/docs

## 🛠️ Full Command Reference

### Backend Commands

```bash
# Start backend
python -m uvicorn app.main:app --reload

# Start backend on different port
python -m uvicorn app.main:app --reload --port 8080

# Start without auto-reload (production-like)
python -m uvicorn app.main:app
```

### Frontend Commands

```bash
# Serve frontend on port 3000
cd frontend
python -m http.server 3000

# Serve on different port
python -m http.server 8080
```

## 🎨 What You'll See

### Login Page
- Beautiful gradient background
- Login and Register tabs
- Form validation
- Error messages

### Dashboard
- Statistics cards showing:
  - Total Prescriptions
  - Pending Review
  - Synced Today
- Upload area for prescription images
- List of recent prescriptions
- User profile with logout

## ✅ Verification Checklist

- [ ] Backend running on http://localhost:8000
- [ ] Can access http://localhost:8000/docs
- [ ] Frontend opens in browser
- [ ] Can register a new user
- [ ] Can login successfully
- [ ] Dashboard loads correctly
- [ ] Can see statistics (even if 0)

## 🐛 Common Issues

### Backend won't start
```bash
# Make sure dependencies are installed
pip install -r requirements.txt

# Check if port 8000 is already in use
# On Windows:
netstat -ano | findstr :8000
```

### Frontend shows connection error
- Make sure backend is running first
- Check if backend is on http://localhost:8000
- Try opening browser DevTools (F12) to see errors

### Can't register/login
- Backend API endpoints need to be implemented
- Check http://localhost:8000/docs to see available endpoints
- For now, the frontend is ready but needs backend endpoints

## 📚 Project Structure

```
prescription-ocr/
├── app/                    # Backend (FastAPI)
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   ├── security/          # Auth & JWT
│   ├── services/          # Business logic
│   ├── utils/             # Config, logging, DB
│   └── main.py            # FastAPI app
├── frontend/              # Frontend (HTML/CSS/JS)
│   ├── index.html         # Login page
│   ├── dashboard.html     # Dashboard
│   ├── styles.css         # Styles
│   ├── auth.js            # Auth logic
│   └── dashboard.js       # Dashboard logic
├── requirements.txt       # Python dependencies
└── .env                   # Configuration
```

## 🎉 You're All Set!

The application is now running with:
- ✅ Backend API with database
- ✅ Beautiful frontend interface
- ✅ Authentication system
- ✅ Dashboard with statistics
- ✅ Prescription upload capability

Next steps: Implement the remaining API endpoints to make the frontend fully functional!
