import os
import uuid
import numpy as np
import cv2
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.utils.file_storage import LocalFileStorage
from app.models.employee import Employee


class RecognitionService:
    def __init__(self, storage: LocalFileStorage | None = None):
        self.storage = storage or LocalFileStorage()

    def register_face(self, db: Session, employee_id: str, upload: UploadFile) -> bool:
        # Validate employee exists
        employee: Employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")

        # Save uploaded image to storage/faces/{employee_id}/
        faces_dir = os.path.join(self.storage.base_path, "faces", str(employee_id))
        os.makedirs(faces_dir, exist_ok=True)

        ext = os.path.splitext(upload.filename)[1] or ".jpg"
        filename = f"face_{uuid.uuid4().hex}{ext}"
        dest_path = os.path.join(faces_dir, filename)

        with open(dest_path, "wb") as fh:
            fh.write(upload.file.read())

        # Load image for embedding generation
        img = cv2.imread(dest_path)
        if img is None:
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid image")

        # Import the matcher lazily (may require heavy libs)
        try:
            from ai_pipeline.recognition.matcher import FaceMatcher
            from ai_pipeline.interfaces import FaceDetection, BoundingBox

            matcher = FaceMatcher()

            # Create a FaceDetection object; landmarks empty, bbox covers the image
            h, w = img.shape[:2]
            bbox = BoundingBox(x=0, y=0, width=w, height=h, confidence=1.0)
            face_detection = FaceDetection(bbox=bbox, face_crop=img, landmarks=[])

            success = matcher.register_face(employee_id=str(employee_id), face=face_detection, employee_name=employee.name)
            return bool(success)
        except Exception as exc:
            # Log and surface a 500 error
            raise HTTPException(status_code=500, detail=f"Face registration failed: {exc}")


recognition_service = RecognitionService()
