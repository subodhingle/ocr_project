"""Medicine API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated, List

from app.utils.database import get_db
from app.models import Medicine, User
from app.schemas.prescription import MedicineResponse
from app.security import get_current_user
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/medicines", tags=["Medicines"])


@router.get("/", response_model=List[MedicineResponse])
async def list_medicines(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 1000
):
    """List all medicines."""
    medicines = db.query(Medicine).offset(skip).limit(limit).all()
    return medicines


@router.get("/{medicine_id}", response_model=MedicineResponse)
async def get_medicine(
    medicine_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    """Get medicine by ID."""
    medicine = db.query(Medicine).filter(Medicine.id == medicine_id).first()
    
    if not medicine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found"
        )
    
    return medicine



from app.services import medicine_db
from pydantic import BaseModel


class MedicineSearchResponse(BaseModel):
    """Medicine search response."""
    name: str
    manufacturer: str
    composition: str
    type: str
    pack_size: str
    price: str


@router.get("/search", response_model=List[MedicineSearchResponse])
async def search_medicines(
    q: str,
    current_user: Annotated[User, Depends(get_current_user)],
    limit: int = 10
):
    """Search medicines in the Indian medicine database."""
    results = medicine_db.search_medicines(q, limit=limit)
    
    return [
        MedicineSearchResponse(
            name=med['name'],
            manufacturer=med['manufacturer_name'],
            composition=f"{med.get('short_composition1', '')} {med.get('short_composition2', '')}".strip(),
            type=med['type'],
            pack_size=med['pack_size_label'],
            price=med['price(₹)']
        )
        for med in results
    ]


@router.get("/validate/{medicine_name}")
async def validate_medicine(
    medicine_name: str,
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Validate a medicine name against the database."""
    validation = medicine_db.validate_medicine_name(medicine_name)
    return validation
