# Recognition module — Member 5's module

from ai_pipeline.recognition.embedder import FaceEmbedder
from ai_pipeline.recognition.face_db import BaseFaceDB, JSONFaceDB
from ai_pipeline.recognition.matcher import FaceMatcher

__all__ = [
    "FaceEmbedder",
    "FaceMatcher",
    "BaseFaceDB",
    "JSONFaceDB",
]
