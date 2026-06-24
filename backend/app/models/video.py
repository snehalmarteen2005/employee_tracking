"""Video ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey

from app.database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    status = Column(String(20), default="uploaded")  # uploaded | processing | completed | failed
    duration_seconds = Column(Float)
    frame_count = Column(Integer)
    video_metadata = Column(JSONB, default={})
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)

    # Relationships
    jobs = relationship("VideoJob", back_populates="video", cascade="all, delete-orphan")


class VideoJob(Base):
    __tablename__ = "video_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    video_id = Column(UUID(as_uuid=True), ForeignKey('videos.id'), nullable=False, index=True)
    stage = Column(String(30), nullable=False)  # frames | detection | recognition | tracking | attendance
    status = Column(String(20), default="pending")  # pending | running | completed | failed
    progress = Column(JSONB, default={"percentage": 0})
    error_message = Column(Text)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    video = relationship("Video", back_populates="jobs",
                        foreign_keys=[video_id],
                        primaryjoin="VideoJob.video_id == Video.id")
