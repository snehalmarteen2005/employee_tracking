"""
Metadata Module.

Responsible for compiling video properties (FPS, duration, total frames, saved frames)
into a structured metadata dictionary and saving it as a JSON file under storage/metadata/.
"""

import os
import json
import logging
from typing import Dict, Any

# Configure logger
logger = logging.getLogger("video_processing.metadata")


def generate_metadata(
    video_name: str,
    fps: float,
    duration_seconds: float,
    total_frames: int,
    saved_frames: int,
    frame_rate_used: int
) -> Dict[str, Any]:
    """
    Generates a structured dictionary containing video metadata.

    Args:
        video_name: Name of the video file (e.g. 'office.mp4').
        fps: The original frame rate of the video.
        duration_seconds: The duration of the video in seconds.
        total_frames: Total number of frames in the video.
        saved_frames: The number of frames successfully extracted and saved.
        frame_rate_used: The target FPS frame rate used for extraction (e.g., 1 frame per second).

    Returns:
        Dict[str, Any]: A dictionary containing metadata parameters.
    """
    metadata = {
        "video_name": video_name,
        "fps": round(fps, 2),
        "duration_seconds": round(duration_seconds, 2),
        "total_frames": total_frames,
        "saved_frames": saved_frames,
        "frame_rate_used": frame_rate_used
    }
    logger.debug(f"Metadata generated for {video_name}: {metadata}")
    return metadata


def save_metadata(
    metadata: Dict[str, Any],
    base_dir: str = "storage/metadata"
) -> str:
    """
    Saves the metadata dictionary as a JSON file under storage/metadata/.

    Args:
        metadata: The metadata dictionary.
        base_dir: Directory where the metadata file should be saved.

    Returns:
        str: Absolute path of the saved JSON file.

    Raises:
        IOError: If writing to the file fails.
    """
    os.makedirs(base_dir, exist_ok=True)
    
    # Use video name without extension as the file name
    video_name = metadata.get("video_name", "unknown.mp4")
    video_id = os.path.splitext(video_name)[0]
    
    filename = f"{video_id}.json"
    filepath = os.path.abspath(os.path.join(base_dir, filename))
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"Saved video metadata to {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Failed to save metadata to {filepath}: {str(e)}")
        raise e
