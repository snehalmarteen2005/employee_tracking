"""
Test Video Processor Script.

Verifies the correctness of the Video Processing module (Member 3) by testing:
- load_video()
- extract_frames()
- save_frames()
- process_video()
from both backend/video_processing/ and ai_pipeline/video_processor/.
"""

import os
import sys
import json
import logging
import cv2
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("test_video_processor")


def generate_dummy_video(path: str, duration_sec: int = 4, fps: int = 25) -> None:
    """Generates a dummy video file using OpenCV for isolated testing."""
    logger.info(f"Generating dummy video at {path} ({duration_sec}s at {fps} FPS)...")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    width, height = 640, 480
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(path, fourcc, fps, (width, height))
    
    total_frames = duration_sec * fps
    try:
        for f in range(total_frames):
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            # Draw moving rectangle
            rect_x = int((f / total_frames) * (width - 120))
            cv2.rectangle(frame, (rect_x, 150), (rect_x + 100, 250), (0, 255, 0), -1)
            # Put text
            cv2.putText(
                frame, 
                f"Test Frame {f}", 
                (30, 80), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                1.0, 
                (255, 255, 255), 
                2
            )
            writer.write(frame)
    finally:
        writer.release()
    logger.info("Dummy video generated successfully.")


def run_tests() -> bool:
    """Executes the test suite and returns True if all tests pass."""
    # Define paths
    video_dir = os.path.join("storage", "videos")
    video_path = os.path.join(video_dir, "office_sample.mp4")
    
    # Ensure a video file exists
    if not os.path.exists(video_path):
        generate_dummy_video(video_path, duration_sec=4, fps=25)
        
    logger.info("==============================================")
    logger.info("STEP 1: Testing Backend Video Processing Module")
    logger.info("==============================================")
    
    # Import backend modules
    try:
        from backend.video_processing.video_loader import load_video, get_video_properties
        from backend.video_processing.frame_extractor import extract_frames
        from backend.video_processing.frame_storage import save_frames, FrameStorage
        from backend.video_processing.main import process_video
    except ImportError as e:
        logger.error(f"Failed to import backend modules: {str(e)}")
        return False

    # Test load_video()
    logger.info("Testing load_video()...")
    cap = load_video(video_path)
    assert cap.isOpened(), "VideoCapture was not opened successfully"
    original_fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    logger.info(f"-> load_video() Success: loaded {total_frames} frames at {original_fps} FPS")

    # Test get_video_properties()
    props = get_video_properties(video_path)
    logger.info(f"-> get_video_properties() Success: {props}")
    assert props["fps"] == original_fps
    assert props["total_frames"] == total_frames

    # Test extract_frames()
    logger.info("Testing extract_frames() at 1 FPS...")
    extracted = extract_frames(video_path, fps=1)
    # 4s video at 1 FPS should yield exactly 4 frames
    logger.info(f"-> extract_frames() Success: extracted {len(extracted)} frames")
    assert len(extracted) == 4, f"Expected 4 frames, extracted {len(extracted)}"
    
    # Test save_frames()
    logger.info("Testing save_frames()...")
    saved_paths = save_frames(extracted, "office_sample", base_dir="storage/frames")
    logger.info(f"-> save_frames() Success: saved {len(saved_paths)} frames to disk")
    assert len(saved_paths) == 4, "Not all frames were saved"
    for p in saved_paths:
        assert os.path.exists(p), f"Saved frame path does not exist: {p}"

    # Test process_video() (Orchestration)
    logger.info("Testing full process_video() orchestrator...")
    pipeline_result = process_video(video_path, fps=1)
    logger.info("-> process_video() Success! Resulting JSON:")
    print(json.dumps(pipeline_result, indent=2))
    assert pipeline_result["status"] == "success"
    assert pipeline_result["metadata"]["saved_frames"] == 4

    logger.info("==============================================")
    logger.info("STEP 2: Testing AI Pipeline FrameExtractor & Interfaces")
    logger.info("==============================================")
    
    try:
        from ai_pipeline.video_processor.extractor import FrameExtractor
        from ai_pipeline.video_processor.storage import FrameStorage as AIFrameStorage
        from ai_pipeline.interfaces import FrameData
    except ImportError as e:
        logger.error(f"Failed to import ai_pipeline modules: {str(e)}")
        return False

    # Test FrameExtractor instantiation
    extractor = FrameExtractor(output_dir="storage/frames")
    
    # Test get_video_metadata()
    ai_meta = extractor.get_video_metadata(video_path)
    logger.info(f"-> FrameExtractor.get_video_metadata() Success: {ai_meta}")
    assert ai_meta["total_frames"] == total_frames

    # Test extract_frames() returning FrameData objects
    logger.info("Testing FrameExtractor.extract_frames() at 1 FPS...")
    ai_frames = extractor.extract_frames(video_path, fps=1)
    logger.info(f"-> FrameExtractor.extract_frames() Success: got {len(ai_frames)} FrameData objects")
    assert len(ai_frames) == 4, f"Expected 4 FrameData objects, got {len(ai_frames)}"
    
    for idx, fd in enumerate(ai_frames):
        assert isinstance(fd, FrameData), f"Expected FrameData instance, got {type(fd)}"
        assert fd.image is not None
        assert os.path.exists(fd.image_path)
        logger.info(f"   Frame {idx+1}: frame_number={fd.frame_number}, timestamp_sec={fd.timestamp_sec:.2f}s, path={fd.image_path}")

    # Test AI FrameStorage helper methods
    logger.info("Testing AI FrameStorage methods...")
    ai_storage = AIFrameStorage(base_dir="storage/frames")
    loaded_frame = ai_storage.get_frame(ai_frames[0].image_path)
    assert loaded_frame is not None, "Failed to load frame from disk"
    assert loaded_frame.shape == (480, 640, 3), f"Unexpected frame shape {loaded_frame.shape}"
    
    # Test cleanup
    logger.info("Testing FrameStorage.cleanup()...")
    ai_storage.cleanup("office_sample")
    assert not os.path.exists(os.path.join("storage", "frames", "office_sample")), "Cleanup failed to delete directory"
    logger.info("-> FrameStorage.cleanup() Success")

    logger.info("==============================================")
    logger.info("ALL TESTS COMPLETED SUCCESSFULLY AND PASSED!")
    logger.info("==============================================")
    return True


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
