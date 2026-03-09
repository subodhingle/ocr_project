"""Prescription schemas."""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import List
from app.models.base import SyncStatus


class MedicineResponse(BaseModel):
    """Medicine response schema."""
    id: int
    name: str
    dosage: str
    frequency: str
    duration: str
    instructions: str | None

    model_config = {"from_attributes": True}


class PrescriptionUpload(BaseModel):
    """Prescription upload schema."""
    patient_id: int
    location_lat: float | None = None
    location_lng: float | None = None


class PrescriptionResponse(BaseModel):
    """Prescription response schema."""
    id: int
    client_uuid: str
    patient_id: int
    asha_worker_id: int
    raw_ocr_text: str | None
    medicines: List[MedicineResponse]
    sync_status: SyncStatus
    needs_review: bool
    created_at: datetime
    synced_at: datetime | None

    model_config = {"from_attributes": True}


class OfflinePrescription(BaseModel):
    """Offline prescription schema for sync."""
    client_uuid: str
    patient_id: int
    image_base64: str
    location_lat: float | None = None
    location_lng: float | None = None
    created_at: datetime


class SyncBatchRequest(BaseModel):
    """Sync batch request schema."""
    prescriptions: List[OfflinePrescription]


class SyncItemResult(BaseModel):
    """Sync item result schema."""
    client_uuid: str
    status: str  # SUCCESS, FAILED, DUPLICATE
    server_id: int | None = None
    error: str | None = None


class SyncBatchResponse(BaseModel):
    """Sync batch response schema."""
    batch_id: str
    total: int
    successful: int
    failed: int
    results: List[SyncItemResult]
