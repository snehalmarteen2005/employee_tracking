"""
Person Detector — Member 4 implements this.

Uses YOLOv8 to detect people in frames.
"""

import numpy as np

# Monkeypatch torch.load to default to weights_only=False for PyTorch 2.6+ compatibility with YOLOv8
try:
    import torch
    original_load = torch.load
    def patched_load(*args, **kwargs):
        if 'weights_only' not in kwargs:
            kwargs['weights_only'] = False
        return original_load(*args, **kwargs)
    torch.load = patched_load
except Exception:
    pass

from ultralytics import YOLO
from ai_pipeline.interfaces import FrameData, PersonDetection, BoundingBox


class PersonDetector:
    """Detect persons in video frames using YOLOv8."""

    def __init__(self, model_path: str = "yolov8n.pt", confidence_threshold: float = 0.5):
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        # Load YOLO model
        self.model = YOLO(self.model_path)

    def detect_persons(self, frame: FrameData) -> list[PersonDetection]:
        """
        Detect all persons in a single frame.

        Args:
            frame: FrameData containing the video frame image and metadata.

        Returns:
            list[PersonDetection]: List of detected persons with their bounding boxes and crops.
        """
        if frame.image is None or frame.image.size == 0:
            return []

        try:
            # Run YOLOv8 detection on the frame image
            results = self.model(frame.image, conf=self.confidence_threshold, verbose=False)
            
            persons = []
            if not results:
                return []

            # We only care about the first result since we passed one image
            result = results[0]
            boxes = result.boxes

            for box in boxes:
                # Class 0 is person in COCO dataset
                cls_id = int(box.cls[0].item())
                if cls_id != 0:
                    continue

                # Get confidence
                conf = float(box.conf[0].item())

                # Get xyxy coordinates
                xyxy = box.xyxy[0].tolist()
                x1, y1, x2, y2 = xyxy

                # Convert coordinates to absolute integers within frame bounds
                h, w = frame.image.shape[:2]
                x1_int = max(0, int(round(x1)))
                y1_int = max(0, int(round(y1)))
                x2_int = min(w, int(round(x2)))
                y2_int = min(h, int(round(y2)))

                width_val = x2_int - x1_int
                height_val = y2_int - y1_int

                # Skip invalid boxes
                if width_val <= 0 or height_val <= 0:
                    continue

                # Create BoundingBox object
                bbox = BoundingBox(
                    x=x1_int,
                    y=y1_int,
                    width=width_val,
                    height=height_val,
                    confidence=conf
                )

                # Crop person image
                person_crop = frame.image[y1_int:y2_int, x1_int:x2_int].copy()

                # Append PersonDetection object
                persons.append(PersonDetection(bbox=bbox, person_crop=person_crop))

            return persons

        except Exception as e:
            # Fallback and log error
            print(f"Error during person detection: {e}")
            return []
