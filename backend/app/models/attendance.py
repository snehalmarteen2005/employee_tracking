"""Attendance ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Date, DateTime, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey

from app.database import Base


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey('employees.id'), nullable=False, index=True)
    video_id = Column(UUID(as_uuid=True), ForeignKey('videos.id'), index=True)
    attendance_date = Column(Date, nullable=False, index=True)
    first_seen_at = Column(DateTime)
    last_seen_at = Column(DateTime)
    total_minutes_present = Column(Integer, default=0)
    break_duration_minutes = Column(Integer, default=0)
    status = Column(String(20), default="present")  # present | absent | partial
    timeline = Column(JSONB, default=[])
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("employee_id", "attendance_date", "video_id", name="uq_attendance_employee_date_video"),
    )

    employee = relationship("Employee", back_populates="attendance_records",
                           foreign_keys=[employee_id],
                           primaryjoin="AttendanceRecord.employee_id == Employee.id")
