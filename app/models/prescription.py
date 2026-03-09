"""Prescription model."""
from sqlalchemy import String, Text, Boolean, Float, ForeignKey, Enum, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Dict, Any, TYPE_CHECKING
from datetime import datetime

from app.models.base import Base, TimestampMixin, SyncStatus

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.patient import Patient
    from app.models.medicine import Medicine


class Prescription(Base, TimestampMixin):
    """Prescription model."""
    __tablename__ = "prescriptions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    client_uuid: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    asha_worker_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    image_path: Mapped[str] = mapped_column(String(255), nullable=False)
    raw_ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    parsed_data: Mapped[Dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    sync_status: Mapped[SyncStatus] = mapped_column(
        Enum(SyncStatus),
        default=SyncStatus.PENDING,
        nullable=False
    )
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    location_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="prescriptions")
    asha_worker: Mapped["User"] = relationship(
        "User",
        back_populates="prescriptions",
        foreign_keys=[asha_worker_id]
    )
    medicines: Mapped[List["Medicine"]] = relationship(
        "Medicine",
        back_populates="prescription",
        cascade="all, delete-orphan"
    )
