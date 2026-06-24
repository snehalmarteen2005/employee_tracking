"""
Frame File Management Utilities for the AI pipeline.

Provides disk storage operations for individual frames, including saving, loading,
and cleaning up files.
"""

import os
import shutil
import logging
import cv2
import numpy as np

# Configure logger
logger = logging.getLogger("ai_pipeline.video_processor.storage")


class FrameStorage:
    """
    Manages storing, retrieving, and cleaning up frame images.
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
        Saves a single frame to disk under storage/frames/{video_id}/frame_{frame_number:04d}.jpg.

        Args:
            frame: The image as a numpy BGR array.
            video_id: Name of the video (without extension) or unique identifier.
            frame_number: The sequential number of the saved frame (1-indexed).

        Returns:
            str: Path to the saved frame file.

        Raises:
            IOError: If writing to the disk fails.
        """
        video_dir = os.path.join(self.base_dir, video_id)
        os.makedirs(video_dir, exist_ok=True)

        filename = f"frame_{frame_number:04d}.jpg"
        filepath = os.path.join(video_dir, filename)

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
            path: Path to the frame image.

        Returns:
            np.ndarray: The loaded frame image.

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
        Deletes all frames for a video.

        Args:
            video_id: Name of the video.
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
