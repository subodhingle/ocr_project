"""Patient model."""
from sqlalchemy import String, Integer, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

from app.models.base import Base, TimestampMixin, Gender

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.prescription import Prescription


class Patient(Base, TimestampMixin):
    """Patient model."""
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    patient_id: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    gender: Mapped[Gender] = mapped_column(Enum(Gender), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    # Relationships
    created_by_user: Mapped["User"] = relationship("User", back_populates="patients")
    prescriptions: Mapped[List["Prescription"]] = relationship(
        "Prescription",
        back_populates="patient"
    )
