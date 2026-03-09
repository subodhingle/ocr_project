# Frontend Guide

## 📁 Frontend Location

The frontend is located in the `frontend/` folder:

```
frontend/
├── index.html       # Login/Register page
├── dashboard.html   # Main dashboard
├── styles.css       # All styles
├── auth.js          # Authentication logic
└── dashboard.js     # Dashboard logic
```

## 🚀 How to Access the Frontend

### Option 1: Open Directly in Browser

Simply open `frontend/index.html` in your web browser:

1. Navigate to the `frontend` folder
2. Double-click `index.html`
3. Or right-click → Open with → Your Browser

### Option 2: Use a Simple HTTP Server

For better CORS handling, use a local server:

```bash
# Using Python (recommended)
cd frontend
python -m http.server 3000
```

Then visit: **http://localhost:3000**

### Option 3: Use Live Server (VS Code)

If you have VS Code:
1. Install "Live Server" extension
2. Right-click `frontend/index.html`
3. Select "Open with Live Server"

## 🎯 Features

### Login/Register Page (`index.html`)
- ✅ User login
- ✅ New user registration
- ✅ Role selection (ASHA Worker, Supervisor, Admin)
- ✅ Beautiful gradient design
- ✅ Form validation

### Dashboard (`dashboard.html`)
- ✅ Statistics cards (Total, Pending, Synced)
- ✅ Upload prescription images
- ✅ View recent prescriptions
- ✅ Real-time status updates
- ✅ User profile with logout

## 🔧 Configuration

The frontend connects to the backend at `http://localhost:8000`

If your backend runs on a different port, edit these files:
- `frontend/auth.js` - Line 1: `const API_URL = 'http://localhost:8000';`
- `frontend/dashboard.js` - Line 1: `const API_URL = 'http://localhost:8000';`

## 📝 Usage Flow

1. **Start Backend**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

2. **Open Frontend**
   - Open `frontend/index.html` in browser
   - Or run: `cd frontend && python -m http.server 3000`

3. **Register a New User**
   - Click "Register" tab
   - Fill in details
   - Select role (ASHA_WORKER, SUPERVISOR, or ADMIN)
   - Click "Register"

4. **Login**
   - Enter username and password
   - Click "Login"
   - You'll be redirected to the dashboard

5. **Upload Prescriptions**
   - Click the upload area
   - Select an image file
   - View uploaded prescriptions below

## 🎨 Customization

### Change Colors

Edit `frontend/styles.css`:

```css
/* Primary gradient */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Change to your colors */
background: linear-gradient(135deg, #YOUR_COLOR1 0%, #YOUR_COLOR2 100%);
```

### Add Logo

Replace the SVG in `index.html` with your logo image:

```html
<div class="logo">
    <img src="your-logo.png" alt="Logo" width="60">
</div>
```

## 🐛 Troubleshooting

### "Connection error" message
- Make sure backend is running on http://localhost:8000
- Check browser console for CORS errors
- Try using a local server instead of opening file directly

### Login doesn't work
- Check if backend API endpoints are implemented
- Open browser DevTools (F12) → Network tab
- See if requests are reaching the backend

### Styles not loading
- Make sure all files are in the `frontend/` folder
- Check file paths in HTML files
- Clear browser cache (Ctrl+F5)

## 📱 Mobile Responsive

The frontend is fully responsive and works on:
- ✅ Desktop browsers
- ✅ Tablets
- ✅ Mobile phones

## 🔐 Security Notes

- Tokens are stored in localStorage
- HTTPS should be used in production
- Never commit real API keys or secrets
- Implement proper CORS in production

## 🚀 Next Steps

1. Implement remaining API endpoints in backend
2. Add more features (patient management, reports)
3. Add image preview before upload
4. Implement OCR result display
5. Add prescription editing capabilities
