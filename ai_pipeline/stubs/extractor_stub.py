"""
Stub for FrameExtractor to allow the pipeline to run without OpenCV.
"""
from ai_pipeline.interfaces import BaseVideoProcessor, FrameData
import numpy as np

class StubFrameExtractor(BaseVideoProcessor):
    def __init__(self, output_dir: str = "storage/frames"):
        self.output_dir = output_dir

    def extract_frames(self, video_path: str, fps: int = 1) -> list[FrameData]:
        # Return a single dummy frame to keep the pipeline moving
        dummy_image = np.zeros((100, 100, 3), dtype=np.uint8)
        return [
            FrameData(
                frame_number=0,
                timestamp_sec=0.0,
                image=dummy_image,
                image_path="dummy.jpg"
            )
        ]

    def get_video_metadata(self, video_path: str) -> dict:
        return {
            "duration": 120.0,
            "width": 1920,
            "height": 1080,
            "total_frames": 3600,
            "original_fps": 30.0
        }
