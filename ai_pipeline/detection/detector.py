"""
Combined Detector — Member 4 implements this.

Coordinates YOLOv8 person detection and RetinaFace face detection.
"""

from ai_pipeline.interfaces import BaseDetector, FrameData, PersonDetection, FaceDetection, DetectionResult
from ai_pipeline.detection.person_detector import PersonDetector
from ai_pipeline.detection.face_detector import FaceDetector


class Detector(BaseDetector):
    """Combined detector that performs person detection and face detection."""

    def __init__(self, person_model_path: str = "yolov8n.pt", person_conf: float = 0.5, face_conf: float = 0.8):
        self.person_detector = PersonDetector(model_path=person_model_path, confidence_threshold=person_conf)
        self.face_detector = FaceDetector(confidence_threshold=face_conf)

    def detect_persons(self, frame: FrameData) -> list[PersonDetection]:
        """
        Detect all persons in a frame using YOLOv8.

        Args:
            frame: FrameData containing the video frame image.

        Returns:
            list[PersonDetection]: List of detected persons.
        """
        return self.person_detector.detect_persons(frame)

    def detect_faces(self, persons: list[PersonDetection]) -> list[FaceDetection]:
        """
        Detect faces within person crops using RetinaFace.

        Args:
            persons: List of detected persons.

        Returns:
            list[FaceDetection]: List of detected faces.
        """
        return self.face_detector.detect_faces(persons)

    def detect(self, frame: FrameData) -> DetectionResult:
        """
        Full detection pipeline: persons → faces. Combines both steps.

        Args:
            frame: FrameData containing the video frame image.

        Returns:
            DetectionResult: The combined detection results containing persons and faces.
        """
        try:
            persons = self.detect_persons(frame)
            faces = self.detect_faces(persons)
            return DetectionResult(
                frame_number=frame.frame_number,
                timestamp_sec=frame.timestamp_sec,
                persons=persons,
                faces=faces
            )
        except Exception as e:
            print(f"Error during combined detection: {e}")
            return DetectionResult(
                frame_number=frame.frame_number,
                timestamp_sec=frame.timestamp_sec,
                persons=[],
                faces=[]
            )
