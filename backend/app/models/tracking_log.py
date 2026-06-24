"""Tracking Log ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey

from app.database import Base


class TrackingLog(Base):
    __tablename__ = "tracking_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    video_id = Column(UUID(as_uuid=True), ForeignKey('videos.id'), nullable=False, index=True)
    employee_id = Column(UUID(as_uuid=True), ForeignKey('employees.id'), index=True)  # nullable until identified
    track_id = Column(Integer, nullable=False)
    frame_number = Column(Integer, nullable=False)
    frame_timestamp = Column(DateTime)
    bounding_box = Column(JSONB, nullable=False)  # {x, y, w, h}
    zone = Column(String(50))
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="tracking_logs",
                           foreign_keys=[employee_id],
                           primaryjoin="TrackingLog.employee_id == Employee.id")
