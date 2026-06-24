"""
Frame Extractor — Member 3 implements this module.

Responsible for:
- Loading video files using OpenCV
- Extracting frames at configurable FPS
- Saving frames to storage/frames/
- Returning FrameData objects for the detection module
"""

import os
import logging
from typing import List, Dict, Any
import cv2

from ai_pipeline.interfaces import BaseVideoProcessor, FrameData
from ai_pipeline.video_processor.storage import FrameStorage

# Configure logger
logger = logging.getLogger("ai_pipeline.video_processor.extractor")


class FrameExtractor(BaseVideoProcessor):
    """Extract frames from video files."""

    def __init__(self, output_dir: str = "storage/frames"):
        """
        Initializes the FrameExtractor.

        Args:
            output_dir: Base directory to save extracted frames.
        """
        self.output_dir = os.path.abspath(output_dir)
        self.storage = FrameStorage(base_dir=self.output_dir)

    def extract_frames(self, video_path: str, fps: int = 1) -> List[FrameData]:
        """
        Extract frames from video at the specified FPS.

        Args:
            video_path: Path to the input video file.
            fps: Number of frames to extract per second of video.

        Returns:
            List of FrameData objects containing frame images and metadata.

        Raises:
            FileNotFoundError: If the video file is missing.
            ValueError: If the video is corrupted or parameters are invalid.
        """
        if not os.path.exists(video_path):
            logger.error(f"Video file not found at: {video_path}")
            raise FileNotFoundError(f"Video file not found: {video_path}")

        if fps <= 0:
            logger.error(f"Invalid FPS requested: {fps}. FPS must be greater than 0.")
            raise ValueError("FPS must be greater than 0.")

        logger.info(f"Opening video file: {video_path}")
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            logger.error(f"Failed to open video file (corrupted or unsupported format): {video_path}")
            raise ValueError(f"Failed to open video file: {video_path}")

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

            video_name = os.path.basename(video_path)
            video_id = os.path.splitext(video_name)[0]
            
            frame_data_objects = []
            seeking_successful = True

            # Try seeking (fastest)
            for i, target_idx in enumerate(target_indices):
                cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)
                ret, frame = cap.read()
                if not ret or frame is None:
                    logger.warning(f"Seeking failed for frame index {target_idx}. Falling back to sequential read.")
                    seeking_successful = False
                    break

                save_idx = i + 1
                image_path = self.storage.save_frame(frame, video_id, save_idx)
                timestamp = target_idx / original_fps
                
                frame_data_objects.append(
                    FrameData(
                        frame_number=target_idx,
                        timestamp_sec=timestamp,
                        image=frame,
                        image_path=image_path
                    )
                )

            # Fallback to sequential read if seeking failed
            if not seeking_successful:
                logger.info("Performing sequential frame extraction fallback...")
                # Reset video capture to beginning
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                frame_data_objects.clear()
                
                # Cleanup partially saved frames
                self.storage.cleanup(video_id)

                target_set = set(target_indices)
                target_to_save_index = {idx: i + 1 for i, idx in enumerate(target_indices)}
                current_idx = 0
                saved_count = 0

                while saved_count < len(target_indices):
                    ret, frame = cap.read()
                    if not ret or frame is None:
                        break

                    if current_idx in target_set:
                        save_idx = target_to_save_index[current_idx]
                        image_path = self.storage.save_frame(frame, video_id, save_idx)
                        timestamp = current_idx / original_fps
                        
                        frame_data_objects.append(
                            FrameData(
                                frame_number=current_idx,
                                timestamp_sec=timestamp,
                                image=frame,
                                image_path=image_path
                            )
                        )
                        saved_count += 1

                    current_idx += 1

            logger.info(f"Successfully extracted {len(frame_data_objects)} frames.")
            return frame_data_objects

        finally:
            cap.release()

    def get_video_metadata(self, video_path: str) -> Dict[str, Any]:
        """
        Get metadata about a video file.

        Args:
            video_path: Path to the video file.

        Returns:
            Dict[str, Any] with keys: duration, width, height, total_frames, original_fps

        Raises:
            FileNotFoundError: If the video file is missing.
            ValueError: If the video is corrupted or cannot be opened.
        """
        if not os.path.exists(video_path):
            logger.error(f"Video file not found at: {video_path}")
            raise FileNotFoundError(f"Video file not found: {video_path}")

        logger.info(f"Opening video file to get metadata: {video_path}")
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            logger.error(f"Failed to open video file: {video_path}")
            raise ValueError(f"Failed to open video file: {video_path}")

        try:
            fps = float(cap.get(cv2.CAP_PROP_FPS))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            duration = 0.0
            if fps > 0:
                duration = total_frames / fps

            logger.debug(
                f"Video properties parsed: FPS={fps}, Total Frames={total_frames}, "
                f"Resolution={width}x{height}, Duration={duration:.2f}s"
            )

            return {
                "duration": duration,
                "width": width,
                "height": height,
                "total_frames": total_frames,
                "original_fps": fps
            }
        finally:
            cap.release()
