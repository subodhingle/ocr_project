# Admin Dashboard Guide

## Admin Credentials
- **Username:** `admin`
- **Password:** `admin123`
- **Role:** ADMIN

⚠️ **Important:** Change the password after first login!

## Access the Admin Dashboard

1. **Start the Backend** (if not running):
   ```bash
   venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```
   Backend runs on: http://localhost:8000

2. **Start the Frontend** (if not running):
   ```bash
   python -m http.server 3000 --directory frontend
   ```
   Frontend runs on: http://localhost:3000

3. **Login as Admin:**
   - Go to: http://localhost:3000/index.html
   - Enter username: `admin`
   - Enter password: `admin123`
   - You'll be automatically redirected to the admin dashboard

## Admin Dashboard Features

### Overview Tab
- View system statistics:
  - Total Users
  - Total Patients
  - Total Prescriptions
  - Prescriptions Needing Review

### Users Tab
- View all registered users
- See user details (username, email, role, region)
- Delete users (except yourself)
- Search users

### Patients Tab
- View all patients in the system
- See patient details (name, age, gender, phone, address)
- Delete patients
- Search patients

### Prescriptions Tab
- View all prescriptions
- See prescription status (SYNCED, PENDING, FAILED)
- View OCR extracted text
- View extracted medicines with dosage, frequency, duration
- Delete prescriptions
- Search prescriptions

### Medicines Tab
- View all extracted medicines from prescriptions
- See medicine details (name, dosage, frequency, duration, instructions)
- Search medicines

## OCR Integration

### Current Status
The OCR system is **ready and integrated** with the backend. Here's how it works:

1. **When a prescription image is uploaded:**
   - Image is saved to the `uploads/` folder
   - OCR service processes the image
   - Text is extracted from the prescription
   - Medical parser extracts structured data (medicines, dosages, frequencies)
   - Data is stored in the database

2. **Mock OCR (Development Mode):**
   - Currently using mock OCR for testing
   - Returns simulated prescription text
   - Example output:
     ```
     Dr. John Smith
     Medical Clinic
     
     Patient: Test Patient
     Date: 2026-02-25
     
     Rx:
     1. Amoxicillin 500mg - TDS x 7 days
     2. Paracetamol 650mg - SOS for fever
     3. Cetirizine 10mg - OD x 5 days
     ```

3. **Production OCR (Sarvome API):**
   - To enable real OCR, update `.env`:
     ```
     SARVOME_API_URL=https://api.sarvome.ai/ocr
     SARVOME_API_TOKEN=your-actual-token-here
     ```
   - Then in `app/services/ocr_service.py`, change line 127:
     ```python
     # Change from:
     result = self.mock_ocr_result(image_path)
     
     # To:
     result = await self.process_image(image_path)
     ```

### Medical Entity Extraction
The system automatically extracts:
- **Medicine Names:** Amoxicillin, Paracetamol, etc.
- **Dosages:** 500mg, 650mg, 10mg
- **Frequencies:** OD (Once daily), BD (Twice daily), TDS (Three times daily), SOS (As needed)
- **Duration:** 7 days, 5 days, etc.
- **Instructions:** Full prescription line

### Viewing OCR Results
1. Go to Prescriptions tab in admin dashboard
2. Click on any prescription row
3. Modal will show:
   - Raw OCR extracted text
   - Parsed medicines with all details
   - Prescription metadata

## Testing the System

### Test Regular User Login
```bash
Username: testuser
Password: password123
```
This will redirect to the regular dashboard (not admin).

### Test Admin Login
```bash
Username: admin
Password: admin123
```
This will redirect to the admin dashboard with full access.

### Upload a Prescription
1. Login as regular user (testuser)
2. Click "Create Test Patient First" button
3. Upload any image file (jpg, png, pdf)
4. OCR will process it automatically
5. View results in the dashboard

### View as Admin
1. Login as admin
2. Go to Prescriptions tab
3. Click on the uploaded prescription
4. See OCR text and extracted medicines

## API Endpoints (Admin Access)

All admin endpoints require authentication with admin role:

- `GET /api/v1/auth/users` - List all users
- `GET /api/v1/auth/users/{id}` - Get user details
- `DELETE /api/v1/auth/users/{id}` - Delete user
- `GET /api/v1/patients/` - List all patients
- `DELETE /api/v1/patients/{id}` - Delete patient
- `GET /api/v1/prescriptions/` - List all prescriptions
- `DELETE /api/v1/prescriptions/{id}` - Delete prescription
- `GET /api/v1/medicines/` - List all medicines

## Security Notes

1. Admin can see ALL data across all users
2. Admin can delete any user except themselves
3. Admin can delete any patient or prescription
4. Regular users can only see their own data
5. JWT tokens expire after 60 minutes (configurable in `.env`)

## Troubleshooting

### Backend not starting?
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Restart backend
venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Frontend not loading?
```bash
# Check if port 3000 is in use
netstat -ano | findstr :3000

# Restart frontend
python -m http.server 3000 --directory frontend
```

### Can't login?
- Make sure backend is running on http://localhost:8000
- Check browser console for errors (F12)
- Clear browser cache (Ctrl+Shift+Delete)
- Try creating admin again: `venv\Scripts\python.exe create_admin.py`

## Next Steps

1. ✅ Backend with OCR integration - COMPLETE
2. ✅ Admin dashboard with full access - COMPLETE
3. ✅ User management - COMPLETE
4. ✅ Patient management - COMPLETE
5. ✅ Prescription management with OCR - COMPLETE
6. 🔄 Connect to real Sarvome OCR API (when ready)
7. 🔄 Deploy to production server
8. 🔄 Add more advanced features (analytics, reports, etc.)
