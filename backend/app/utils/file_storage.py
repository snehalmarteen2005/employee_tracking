"""Simple file storage utilities.

Provides a LocalFileStorage implementation that saves video files,
frames and face crops to the local `storage/` directory. This is a
drop-in replacement for MinIO for local development.
"""
import os
import shutil
from fastapi import UploadFile
from typing import Optional

from app.config import settings


class LocalFileStorage:
    def __init__(self, base_path: Optional[str] = None):
        self.base_path = os.path.abspath(base_path or settings.storage_path)
        os.makedirs(self.base_path, exist_ok=True)

    def save_video(self, upload: UploadFile, filename: Optional[str] = None) -> str:
        """Save an uploaded video file to storage/videos and return its path."""
        videos_dir = os.path.join(self.base_path, "videos")
        os.makedirs(videos_dir, exist_ok=True)

        fname = filename or upload.filename
        dest = os.path.join(videos_dir, fname)
        with open(dest, "wb") as buffer:
            shutil.copyfileobj(upload.file, buffer)
        return dest

    def save_frame(self, video_id: str, frame_number: int, image_bytes: bytes) -> str:
        frames_dir = os.path.join(self.base_path, "frames", video_id)
        os.makedirs(frames_dir, exist_ok=True)
        filename = f"frame_{frame_number:04d}.jpg"
        path = os.path.join(frames_dir, filename)
        with open(path, "wb") as fh:
            fh.write(image_bytes)
        return path

    def get_video_path(self, filename: str) -> str:
        return os.path.join(self.base_path, "videos", filename)
