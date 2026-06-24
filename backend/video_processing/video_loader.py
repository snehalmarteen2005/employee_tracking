"""
Video Loader Module.

Responsible for opening video files using OpenCV and extracting their properties
(FPS, frame count, resolution, duration) with robust error handling and logging.
"""

import os
import logging
from typing import Dict, Any
import cv2

# Configure logger
logger = logging.getLogger("video_processing.video_loader")


def load_video(video_path: str) -> cv2.VideoCapture:
    """
    Loads a video file using OpenCV's VideoCapture.

    Args:
        video_path: Path to the video file.

    Returns:
        cv2.VideoCapture: The opened VideoCapture object.

    Raises:
        FileNotFoundError: If the video file does not exist.
        ValueError: If the video file is corrupted or cannot be opened.
    """
    if not os.path.exists(video_path):
        logger.error(f"Video file not found at: {video_path}")
        raise FileNotFoundError(f"Video file not found: {video_path}")

    logger.info(f"Opening video file: {video_path}")
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        logger.error(f"Failed to open video file (corrupted or unsupported format): {video_path}")
        raise ValueError(f"Failed to open video file: {video_path}")

    logger.info(f"Successfully loaded video: {video_path}")
    return cap


def get_video_properties(video_path: str) -> Dict[str, Any]:
    """
    Extracts basic properties of a video file without keeping it open.

    Args:
        video_path: Path to the video file.

    Returns:
        Dict[str, Any]: A dictionary containing video properties:
            - fps: Frames per second (float)
            - total_frames: Total number of frames (int)
            - width: Width of the video frame in pixels (int)
            - height: Height of the video frame in pixels (int)
            - duration_seconds: Duration of the video in seconds (float)
    """
    cap = load_video(video_path)
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Calculate duration
        duration_seconds = 0.0
        if fps > 0:
            duration_seconds = float(total_frames) / fps
            
        logger.debug(
            f"Video properties parsed: FPS={fps}, Total Frames={total_frames}, "
            f"Resolution={width}x{height}, Duration={duration_seconds:.2f}s"
        )
                     
        return {
            "fps": fps,
            "total_frames": total_frames,
            "width": width,
            "height": height,
            "duration_seconds": duration_seconds
        }
    finally:
        cap.release()
