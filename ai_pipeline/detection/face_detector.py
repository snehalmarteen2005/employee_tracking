"""
Face Detector — Member 4 implements this.

Uses RetinaFace to detect faces within person crops.
"""

import os
import uuid
import cv2
import numpy as np
from insightface.app import FaceAnalysis

from ai_pipeline.interfaces import PersonDetection, FaceDetection, BoundingBox


class FaceDetector:
    """Detect faces within person crops using RetinaFace."""

    def __init__(self, confidence_threshold: float = 0.8):
        self.confidence_threshold = confidence_threshold
        # Load RetinaFace detector (via InsightFace FaceAnalysis, detection module only)
        self.app = FaceAnalysis(name="buffalo_l", allowed_modules=["detection"])
        # ctx_id=-1 forces CPU inference; set det_size to (640, 640) for standard detection resolution
        self.app.prepare(ctx_id=-1, det_size=(640, 640))

    def detect_faces(self, persons: list[PersonDetection]) -> list[FaceDetection]:
        """
        Detect faces in person crops and return aligned face images.

        Args:
            persons: List of PersonDetection objects representing detected people.

        Returns:
            list[FaceDetection]: List of detected faces with their bounding boxes, aligned crops, and landmarks.
        """
        detected_faces = []

        for person in persons:
            if person.person_crop is None or person.person_crop.size == 0:
                continue

            try:
                # Detect faces within the person's crop image
                # FaceAnalysis.get receives a BGR image and returns a list of Face objects
                faces = self.app.get(person.person_crop)
                
                for face in faces:
                    # Filter by detector score/confidence
                    if face.det_score < self.confidence_threshold:
                        continue

                    # Face keypoints (5-point landmarks: left eye, right eye, nose, left mouth, right mouth)
                    # face.kps has shape (5, 2)
                    kps = face.kps

                    # Align and crop the face to 112x112
                    aligned_face = self._align_face(person.person_crop, kps)

                    # Convert coordinates from relative-to-person-crop to relative-to-frame
                    face_bbox = face.bbox  # [x1, y1, x2, y2]
                    
                    x1_frame = person.bbox.x + int(round(face_bbox[0]))
                    y1_frame = person.bbox.y + int(round(face_bbox[1]))
                    x2_frame = person.bbox.x + int(round(face_bbox[2]))
                    y2_frame = person.bbox.y + int(round(face_bbox[3]))

                    width_val = x2_frame - x1_frame
                    height_val = y2_frame - y1_frame

                    # Skip invalid/empty bboxes
                    if width_val <= 0 or height_val <= 0:
                        continue

                    # Create BoundingBox object
                    bbox = BoundingBox(
                        x=x1_frame,
                        y=y1_frame,
                        width=width_val,
                        height=height_val,
                        confidence=float(face.det_score)
                    )

                    # Transform landmarks to frame-relative coordinates
                    landmarks_frame = [
                        (person.bbox.x + float(kp[0]), person.bbox.y + float(kp[1]))
                        for kp in kps
                    ]

                    # Construct FaceDetection object
                    detected_faces.append(
                        FaceDetection(
                            bbox=bbox,
                            face_crop=aligned_face,
                            landmarks=landmarks_frame
                        )
                    )

            except Exception as e:
                print(f"Error during face detection in person crop: {e}")
                continue

        return detected_faces

    def crop_faces(self, faces: list[FaceDetection], output_dir: str = "../storage/faces") -> list[str]:
        """
        Save cropped face images to disk and return file paths.

        Args:
            faces: List of FaceDetection objects.
            output_dir: Directory where face crop images should be saved.

        Returns:
            list[str]: Saved face image file paths.
        """
        saved_paths = []
        if not faces:
            return saved_paths

        try:
            os.makedirs(output_dir, exist_ok=True)
            for face in faces:
                if face.face_crop is None or face.face_crop.size == 0:
                    continue

                # Generate a unique filename
                filename = f"face_{uuid.uuid4().hex}.jpg"
                filepath = os.path.join(output_dir, filename)

                # Normalize path separators for target OS
                filepath = os.path.abspath(filepath)

                # Save face crop image
                success = cv2.imwrite(filepath, face.face_crop)
                if success:
                    saved_paths.append(filepath)
                else:
                    print(f"Failed to save face image to {filepath}")

        except Exception as e:
            print(f"Error saving cropped faces: {e}")

        return saved_paths

    def _align_face(self, image: np.ndarray, landmarks: np.ndarray) -> np.ndarray:
        """
        Align face crop to standard 112x112 size using similarity transform.

        Args:
            image: Original cropped person image containing the face.
            landmarks: 5-point landmarks of the face.

        Returns:
            np.ndarray: Aligned 112x112 face crop image.
        """
        # Standard ArcFace reference 5-point facial coordinates for 112x112
        REFERENCE_FACIAL_POINTS = np.array([
            [38.2946, 51.6963],  # Left eye
            [73.5318, 51.5014],  # Right eye
            [56.0252, 71.7366],  # Nose tip
            [41.5493, 92.3655],  # Left mouth corner
            [70.7299, 92.2041]   # Right mouth corner
        ], dtype=np.float32)

        # Calculate the similarity transformation matrix (rotation, scaling, translation)
        # to map detected landmarks to standard coordinates.
        tfm, inliers = cv2.estimateAffinePartial2D(landmarks, REFERENCE_FACIAL_POINTS)
        
        if tfm is None:
            # Fallback to direct resize if transformation estimation fails
            return cv2.resize(image, (112, 112))

        # Apply the affine transformation to align face
        aligned = cv2.warpAffine(image, tfm, (112, 112))
        return aligned
