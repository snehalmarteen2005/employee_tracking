"""
Main Entrypoint for the Video Processing Module.

Orchestrates the steps: Load Video -> Extract Frames -> Save Frames -> Generate Metadata.
Also acts as a CLI script for manual testing and verification.
"""

import os
import argparse
import logging
import json
from typing import Dict, Any

from backend.video_processing.video_loader import get_video_properties
from backend.video_processing.frame_extractor import extract_frames
from backend.video_processing.frame_storage import save_frames
from backend.video_processing.metadata import generate_metadata, save_metadata

# Configure logger
logger = logging.getLogger("video_processing.main")


def process_video(
    video_path: str,
    fps: int = 1,
    frames_dir: str = "storage/frames",
    metadata_dir: str = "storage/metadata"
) -> Dict[str, Any]:
    """
    Executes the full video processing pipeline.
    
    Pipeline Steps:
        1. Load Video Properties
        2. Extract Frames at target FPS
        3. Save Frames to disk
        4. Generate and save Metadata JSON
        5. Return results summary
        
    Args:
        video_path: Path to the input video file.
        fps: Target frames to extract per second of video.
        frames_dir: Output base directory for extracted frames.
        metadata_dir: Output base directory for metadata files.
        
    Returns:
        Dict[str, Any]: Dictionary containing status and the video processing metadata.
    """
    video_name = os.path.basename(video_path)
    logger.info(f"Starting pipeline execution for video: {video_name}")
    
    try:
        # Step 1: Load Video and extract properties
        logger.info("[Pipeline 1/5] Extracting video properties...")
        props = get_video_properties(video_path)
        
        # Step 2: Extract frames
        logger.info(f"[Pipeline 2/5] Sub-sampling frames at {fps} FPS...")
        extracted = extract_frames(video_path, fps=fps)
        
        # Step 3: Save frames
        logger.info("[Pipeline 3/5] Saving extracted frames to disk...")
        saved_paths = save_frames(extracted, video_name, base_dir=frames_dir)
        
        # Step 4: Generate Metadata
        logger.info("[Pipeline 4/5] Generating metadata...")
        meta = generate_metadata(
            video_name=video_name,
            fps=props["fps"],
            duration_seconds=props["duration_seconds"],
            total_frames=props["total_frames"],
            saved_frames=len(saved_paths),
            frame_rate_used=fps
        )
        
        # Step 5: Save Metadata JSON
        logger.info("[Pipeline 5/5] Saving metadata JSON to disk...")
        meta_path = save_metadata(meta, base_dir=metadata_dir)
        
        logger.info(f"Pipeline execution completed successfully for {video_name}.")
        return {
            "status": "success",
            "message": "Video processed and frames extracted successfully",
            "metadata": meta,
            "saved_frames_paths": saved_paths,
            "metadata_file_path": meta_path
        }
        
    except Exception as e:
        logger.error(f"Pipeline failed for video {video_name} due to error: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "message": f"Processing failed: {str(e)}",
            "metadata": None,
            "saved_frames_paths": [],
            "metadata_file_path": None
        }


def setup_standalone_logging():
    """Sets up basic logging configuration for CLI script runs."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )


if __name__ == "__main__":
    setup_standalone_logging()
    
    parser = argparse.ArgumentParser(description="AI-Based Employee Tracking - Video Processing Module")
    parser.add_argument("--video", type=str, required=True, help="Path to the video file to process")
    parser.add_argument("--fps", type=int, default=1, help="Frames per second to extract (default: 1)")
    parser.add_argument("--frames-dir", type=str, default="storage/frames", help="Output directory for frames")
    parser.add_argument("--metadata-dir", type=str, default="storage/metadata", help="Output directory for metadata")
    
    args = parser.parse_args()
    
    result = process_video(
        video_path=args.video,
        fps=args.fps,
        frames_dir=args.frames_dir,
        metadata_dir=args.metadata_dir
    )
    
    print("\n--- Pipeline Result Summary ---")
    print(json.dumps(result, indent=2))
