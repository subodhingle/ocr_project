"""API routes."""
from fastapi import APIRouter
from app.api import auth, patients, prescriptions, medicines, training, layoutlm, visualization

api_router = APIRouter(prefix="/api/v1")

# Include all routers
api_router.include_router(auth.router)
api_router.include_router(patients.router)
api_router.include_router(prescriptions.router)
api_router.include_router(medicines.router)
api_router.include_router(training.router)
api_router.include_router(layoutlm.router)
api_router.include_router(visualization.router)

__all__ = ["api_router"]
