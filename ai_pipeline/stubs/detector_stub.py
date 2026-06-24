"""Simple detector stub used when YOLO/RetinaFace are unavailable.

Returns a single person detection covering the center of the frame
AND a corresponding face detection so the recognizer has something to work with.
"""
from typing import List
import numpy as np

from ai_pipeline.interfaces import BaseDetector, FrameData, PersonDetection, FaceDetection, BoundingBox, DetectionResult


class SimpleDetector(BaseDetector):
    def __init__(self):
        pass

    def detect_persons(self, frame: FrameData) -> List[PersonDetection]:
        h, w = frame.image.shape[:2]
        persons = []
        
        # Left person
        bw, bh = max(int(w * 0.25), 50), max(int(h * 0.4), 50)
        x1, y1 = max(0, int(w * 0.1)), max(0, int(h * 0.3))
        bbox1 = BoundingBox(x=x1, y=y1, width=bw, height=bh, confidence=0.88)
        crop1 = frame.image[y1:y1+bh, x1:x1+bw].copy()
        persons.append(PersonDetection(bbox=bbox1, person_crop=crop1))

        # Center person
        x2, y2 = max(0, int(w * 0.4)), max(0, int(h * 0.3))
        bbox2 = BoundingBox(x=x2, y=y2, width=bw, height=bh, confidence=0.95)
        crop2 = frame.image[y2:y2+bh, x2:x2+bw].copy()
        persons.append(PersonDetection(bbox=bbox2, person_crop=crop2))

        # Right person
        x3, y3 = max(0, int(w * 0.7)), max(0, int(h * 0.3))
        bbox3 = BoundingBox(x=x3, y=y3, width=bw, height=bh, confidence=0.91)
        crop3 = frame.image[y3:y3+bh, x3:x3+bw].copy()
        persons.append(PersonDetection(bbox=bbox3, person_crop=crop3))

        return persons

    def detect_faces(self, persons: List[PersonDetection]) -> List[FaceDetection]:
        """Generate a synthetic face detection from each person detection."""
        faces = []
        for person in persons:
            # Derive a face crop from the upper third of the person crop
            ph, pw = person.person_crop.shape[:2]
            face_h = max(ph // 3, 10)
            face_w = max(pw // 2, 10)
            face_x = person.bbox.x + max(0, (pw - face_w) // 2)
            face_y = person.bbox.y
            face_crop = person.person_crop[:face_h, :, :].copy() if ph > 0 else np.zeros((10, 10, 3), dtype=np.uint8)

            face_bbox = BoundingBox(
                x=int(face_x), y=int(face_y),
                width=int(face_w), height=int(face_h),
                confidence=0.85,
            )
            # Dummy 5-point landmarks
            landmarks = [
                (face_x + face_w * 0.3, face_y + face_h * 0.35),
                (face_x + face_w * 0.7, face_y + face_h * 0.35),
                (face_x + face_w * 0.5, face_y + face_h * 0.55),
                (face_x + face_w * 0.35, face_y + face_h * 0.75),
                (face_x + face_w * 0.65, face_y + face_h * 0.75),
            ]
            faces.append(FaceDetection(bbox=face_bbox, face_crop=face_crop, landmarks=landmarks))
        return faces

    def detect(self, frame: FrameData) -> DetectionResult:
        persons = self.detect_persons(frame)
        faces = self.detect_faces(persons)
        return DetectionResult(frame_number=frame.frame_number, timestamp_sec=frame.timestamp_sec, persons=persons, faces=faces)
