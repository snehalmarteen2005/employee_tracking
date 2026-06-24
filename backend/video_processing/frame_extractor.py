"""
Frame Extractor Module.

Responsible for extracting frames from video files at a specified frame rate (FPS),
using seeking for efficiency, and falling back to sequential read if needed.
"""

import logging
from typing import List, Dict, Any
import cv2
import numpy as np

from backend.video_processing.video_loader import load_video

# Configure logger
logger = logging.getLogger("video_processing.frame_extractor")


def extract_frames(video_path: str, fps: int = 1) -> List[Dict[str, Any]]:
    """
    Extracts frames from a video file at the specified frame rate (FPS).

    Args:
        video_path: Path to the input video file.
        fps: Target number of frames to extract per second of video.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each containing:
            - frame_number: The index of the frame in the original video (0-based) (int)
            - timestamp_sec: The timestamp of the frame in seconds (float)
            - image: The frame image as a BGR numpy array (np.ndarray)
    """
    if fps <= 0:
        logger.error(f"Invalid FPS requested: {fps}. FPS must be greater than 0.")
        raise ValueError("FPS must be greater than 0.")

    cap = load_video(video_path)
    
    try:
        original_fps = float(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if original_fps <= 0 or total_frames <= 0:
            logger.error(
                f"Failed to read valid video properties from {video_path}. "
                f"FPS: {original_fps}, Total Frames: {total_frames}"
            )
            raise ValueError("Invalid video properties (FPS or Frame Count is zero).")

        duration = total_frames / original_fps
        logger.info(
            f"Starting frame extraction for {video_path}. "
            f"Original FPS: {original_fps:.2f}, Total Frames: {total_frames}, "
            f"Duration: {duration:.2f}s, Target FPS: {fps}"
        )

        # Calculate frame step
        frame_step = original_fps / fps
        
        # Calculate target frame indices
        # We target frame indices corresponding to 0s, 1s, 2s, etc.
        num_target_frames = int(duration * fps)
        
        # Ensure we extract at least one frame if the video is shorter than 1 second
        if num_target_frames == 0 and total_frames > 0:
            num_target_frames = 1

        target_indices = []
        for i in range(num_target_frames):
            target_idx = int(i * frame_step)
            if target_idx < total_frames:
                target_indices.append(target_idx)
            else:
                break
        
        logger.info(f"Targeting extraction of {len(target_indices)} frames.")

        extracted_frames = []
        
        # Try seeking (fastest)
        seeking_successful = True
        for target_idx in target_indices:
            # Set the position to the target frame index
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)
            ret, frame = cap.read()
            if not ret or frame is None:
                logger.warning(f"Seeking failed for frame index {target_idx}. Falling back to sequential read.")
                seeking_successful = False
                break
                
            timestamp = target_idx / original_fps
            extracted_frames.append({
                "frame_number": target_idx,
                "timestamp_sec": timestamp,
                "image": frame
            })

        # Fallback to sequential read if seeking failed
        if not seeking_successful:
            logger.info("Performing sequential frame extraction fallback...")
            # Reset video capture to beginning
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            extracted_frames.clear()
            
            target_set = set(target_indices)
            current_idx = 0
            
            while len(extracted_frames) < len(target_indices):
                ret, frame = cap.read()
                if not ret or frame is None:
                    break
                
                if current_idx in target_set:
                    timestamp = current_idx / original_fps
                    extracted_frames.append({
                        "frame_number": current_idx,
                        "timestamp_sec": timestamp,
                        "image": frame
                    })
                
                current_idx += 1

        logger.info(f"Successfully extracted {len(extracted_frames)} frames.")
        return extracted_frames
        
    finally:
        cap.release()
