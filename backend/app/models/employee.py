"""Employee ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey

from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    department = Column(String(100))
    designation = Column(String(100))
    profile_image_path = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    face_embeddings = relationship("FaceEmbedding", back_populates="employee", cascade="all, delete-orphan")
    attendance_records = relationship("AttendanceRecord", back_populates="employee")
    tracking_logs = relationship("TrackingLog", back_populates="employee")


class FaceEmbedding(Base):
    __tablename__ = "face_embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey('employees.id'), nullable=False, index=True)
    face_image_path = Column(String(500))
    confidence_score = Column(String(10), default="0.0")
    created_at = Column(DateTime, default=datetime.utcnow)

    embedding_vector = Column(JSON)

    employee = relationship("Employee", back_populates="face_embeddings",
                           foreign_keys=[employee_id],
                           primaryjoin="FaceEmbedding.employee_id == Employee.id")
