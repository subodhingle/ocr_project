"""Reset database and recreate tables."""
import os
from sqlalchemy import create_engine
from app.models.base import Base
from app.models import User, Patient, Prescription, Medicine, SyncLog
from app.utils.config import settings

# Delete existing database
db_file = "prescription_db.sqlite"
if os.path.exists(db_file):
    os.remove(db_file)
    print(f"✓ Deleted existing database: {db_file}")

# Create new database
engine = create_engine(settings.DATABASE_URL)
Base.metadata.create_all(bind=engine)
print("✓ Created new database with updated schema")
print("\nNow run: venv\\Scripts\\python.exe create_admin.py")
