"""
Frame Storage Module.

Responsible for saving extracted frames to disk, loading them, and cleaning them up.
Saves frames under storage/frames/<video_id>/frame_XXXX.jpg in sequential order.
"""

import os
import shutil
import logging
from typing import List, Dict, Any
import cv2
import numpy as np

# Configure logger
logger = logging.getLogger("video_processing.frame_storage")


class FrameStorage:
    """
    Manages storing, retrieving, and cleaning up video frames on disk.
    """

    def __init__(self, base_dir: str = "storage/frames"):
        """
        Initializes the FrameStorage instance with a base directory.

        Args:
            base_dir: Directory where frame folders are stored.
        """
        self.base_dir = os.path.abspath(base_dir)
        logger.info(f"Initialized FrameStorage at base directory: {self.base_dir}")

    def save_frame(self, frame: np.ndarray, video_id: str, frame_number: int) -> str:
        """
        Saves a single frame to storage/frames/{video_id}/frame_{frame_number:04d}.jpg.

        Args:
            frame: The image as a numpy BGR array.
            video_id: Name of the video (without extension) or unique identifier.
            frame_number: The sequential number of the saved frame (1-indexed).

        Returns:
            str: The absolute path of the saved frame image.

        Raises:
            IOError: If the frame cannot be written to disk.
        """
        video_dir = os.path.join(self.base_dir, video_id)
        os.makedirs(video_dir, exist_ok=True)

        filename = f"frame_{frame_number:04d}.jpg"
        filepath = os.path.join(video_dir, filename)

        # Write image to disk
        success = cv2.imwrite(filepath, frame)
        if not success:
            logger.error(f"Failed to write frame image to {filepath}")
            raise IOError(f"Failed to write frame image to disk: {filepath}")

        logger.debug(f"Saved frame {frame_number} to {filepath}")
        return filepath

    def get_frame(self, path: str) -> np.ndarray:
        """
        Loads a frame image from disk.

        Args:
            path: Absolute or relative path to the frame image file.

        Returns:
            np.ndarray: The loaded BGR frame image.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file is not a valid image.
        """
        if not os.path.exists(path):
            logger.error(f"Frame file not found at: {path}")
            raise FileNotFoundError(f"Frame file not found: {path}")

        image = cv2.imread(path)
        if image is None:
            logger.error(f"Failed to decode frame image at: {path}")
            raise ValueError(f"Failed to decode frame image: {path}")

        return image

    def cleanup(self, video_id: str) -> None:
        """
        Deletes all frames and the subdirectory associated with the video_id.

        Args:
            video_id: Name of the video directory to delete.
        """
        video_dir = os.path.join(self.base_dir, video_id)
        if os.path.exists(video_dir):
            logger.info(f"Cleaning up frames directory: {video_dir}")
            try:
                shutil.rmtree(video_dir)
                logger.info(f"Successfully deleted frames directory: {video_dir}")
            except Exception as e:
                logger.error(f"Error occurred during cleanup of {video_dir}: {str(e)}")
                raise e
        else:
            logger.debug(f"Cleanup directory does not exist, skipping: {video_dir}")


def save_frames(
    frames: List[Dict[str, Any]], 
    video_name: str, 
    base_dir: str = "storage/frames"
) -> List[str]:
    """
    Saves a list of frames to the storage/frames/video_name/ directory.

    Args:
        frames: List of dicts, each with "image" (np.ndarray) and optionally "frame_number".
        video_name: The video filename (e.g. 'office.mp4').
        base_dir: The base directory for frames storage.

    Returns:
        List[str]: List of absolute paths of the saved frame images.
    """
    # Extract video_id (name without extension)
    video_id = os.path.splitext(video_name)[0]
    
    storage = FrameStorage(base_dir=base_dir)
    saved_paths = []
    
    logger.info(f"Saving {len(frames)} frames for video_id: {video_id}")
    for i, frame_data in enumerate(frames):
        # Frame files are sequentially named starting from 1 (1-indexed)
        save_idx = i + 1
        img = frame_data["image"]
        filepath = storage.save_frame(img, video_id, save_idx)
        saved_paths.append(filepath)
        
    logger.info(f"Successfully saved all {len(frames)} frames to disk.")
    return saved_paths
