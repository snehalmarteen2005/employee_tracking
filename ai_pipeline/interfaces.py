"""
AI Pipeline — Common Interfaces & Data Contracts

ALL AI modules MUST use these dataclasses for inter-module communication.
Do NOT modify without team-wide approval.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

# ============================================================
# Data Transfer Objects (passed between modules)
# ============================================================

@dataclass
class FrameData:
    """Output of video_processor → Input of detection module."""
    frame_number: int
    timestamp_sec: float
    image: np.ndarray          # HxWx3 BGR numpy array
    image_path: str            # Path where frame is saved on disk


@dataclass
class BoundingBox:
    """A bounding box with confidence score."""
    x: int
    y: int
    width: int
    height: int
    confidence: float


@dataclass
class PersonDetection:
    """One detected person in a frame."""
    bbox: BoundingBox
    person_crop: np.ndarray    # Cropped person image


@dataclass
class FaceDetection:
    """One detected face within a person region."""
    bbox: BoundingBox
    face_crop: np.ndarray      # Cropped face image (aligned)
    landmarks: list[tuple[float, float]]  # 5-point facial landmarks


@dataclass
class DetectionResult:
    """Output of detection module → Input of recognition module."""
    frame_number: int
    timestamp_sec: float
    persons: list[PersonDetection] = field(default_factory=list)
    faces: list[FaceDetection] = field(default_factory=list)


@dataclass
class RecognitionResult:
    """Output of recognition module → Input of tracker module."""
    frame_number: int
    timestamp_sec: float
    employee_id: Optional[str]     # None if unknown person
    employee_name: Optional[str]
    confidence: float
    embedding: np.ndarray          # 512-dimensional face embedding
    face_image_path: str
    bbox: BoundingBox


@dataclass
class TrackEntry:
    """A single tracking observation in one frame."""
    track_id: int
    frame_number: int
    timestamp_sec: float
    employee_id: Optional[str]
    bbox: BoundingBox
    zone: Optional[str] = None


@dataclass
class AttendanceResult:
    """Final attendance output per employee per video."""
    employee_id: str
    employee_name: str
    first_seen_sec: float
    last_seen_sec: float
    total_minutes: int
    break_minutes: int
    timeline: list[dict] = field(default_factory=list)     # [{time, event, zone}]
    track_entries: list[TrackEntry] = field(default_factory=list)


# ============================================================
# Abstract Base Classes (each module implements one)
# ============================================================

class BaseVideoProcessor(ABC):
    """Member 3 implements this."""

    @abstractmethod
    def extract_frames(self, video_path: str, fps: int = 1) -> list[FrameData]:
        """Extract frames from a video file at the given FPS rate."""
        ...

    @abstractmethod
    def get_video_metadata(self, video_path: str) -> dict:
        """Return video metadata: duration, resolution, total_frames, original_fps."""
        ...


class BaseDetector(ABC):
    """Member 4 implements this."""

    @abstractmethod
    def detect_persons(self, frame: FrameData) -> list[PersonDetection]:
        """Detect all persons in a frame using YOLOv8."""
        ...

    @abstractmethod
    def detect_faces(self, persons: list[PersonDetection]) -> list[FaceDetection]:
        """Detect faces within person crops using RetinaFace."""
        ...

    @abstractmethod
    def detect(self, frame: FrameData) -> DetectionResult:
        """Full detection pipeline: persons → faces. Combines both steps."""
        ...


class BaseRecognizer(ABC):
    """Member 5 implements this."""

    @abstractmethod
    def generate_embedding(self, face: FaceDetection) -> np.ndarray:
        """Generate a 512-d embedding vector from a face image."""
        ...

    @abstractmethod
    def identify_employee(self, face: FaceDetection, threshold: float = 0.6) -> RecognitionResult:
        """Match a face against the employee database and return identity."""
        ...

    @abstractmethod
    def register_face(self, employee_id: str, face: FaceDetection) -> bool:
        """Register a new face embedding for an employee."""
        ...


class BaseTracker(ABC):
    """Member 6 implements this."""

    @abstractmethod
    def update(self, detections: list[RecognitionResult]) -> list[TrackEntry]:
        """Update tracker with new frame detections, return current tracks."""
        ...

    @abstractmethod
    def calculate_attendance(self, all_tracks: list[TrackEntry]) -> list[AttendanceResult]:
        """Calculate attendance from all track entries across a video."""
        ...

    @abstractmethod
    def generate_timeline(self, tracks: list[TrackEntry], employee_id: str) -> list[dict]:
        """Generate movement timeline for one employee."""
        ...
