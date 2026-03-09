"""User model."""
from sqlalchemy import String, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

from app.models.base import Base, TimestampMixin, UserRole

if TYPE_CHECKING:
    from app.models.prescription import Prescription
    from app.models.patient import Patient


class User(Base, TimestampMixin):
    """User model for authentication and authorization."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
    region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    prescriptions: Mapped[List["Prescription"]] = relationship(
        "Prescription",
        back_populates="asha_worker",
        foreign_keys="Prescription.asha_worker_id"
    )
    patients: Mapped[List["Patient"]] = relationship(
        "Patient",
        back_populates="created_by_user"
    )
