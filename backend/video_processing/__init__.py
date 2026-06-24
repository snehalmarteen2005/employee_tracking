"""
Video Processing Module exports.
"""

from backend.video_processing.video_loader import load_video, get_video_properties
from backend.video_processing.frame_extractor import extract_frames
from backend.video_processing.frame_storage import save_frames, FrameStorage
from backend.video_processing.main import process_video

__all__ = [
    "load_video",
    "get_video_properties",
    "extract_frames",
    "save_frames",
    "FrameStorage",
    "process_video"
]
