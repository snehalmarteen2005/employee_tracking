"""Simple recognizer stub that assigns employees from the database.

When the real InsightFace model is unavailable, this stub queries the
employees table and round-robin assigns identities so the pipeline
can produce real attendance data for demo/testing purposes.
"""
from typing import Optional, List
import random
import numpy as np

from ai_pipeline.interfaces import BaseRecognizer, FaceDetection, RecognitionResult, BoundingBox


class SimpleRecognizer(BaseRecognizer):
    def __init__(self):
        self._employees: List[dict] | None = None
        self._assign_index = 0

    def _load_employees(self):
        """Load employees from the database for stub assignment."""
        if self._employees is not None:
            return
        try:
            from app.database import SessionLocal
            from app.models.employee import Employee
            db = SessionLocal()
            emps = db.query(Employee).filter(Employee.is_active == True).all()
            self._employees = [
                {"id": str(e.id), "name": e.name}
                for e in emps
            ]
            db.close()
        except Exception as ex:
            print(f"[SimpleRecognizer] Could not load employees from DB: {ex}")
            self._employees = []

    def generate_embedding(self, face: FaceDetection) -> np.ndarray:
        # Return a random embedding vector (simulates unique face)
        return np.random.randn(512).astype(np.float32)

    def identify_employee(self, face: FaceDetection, threshold: float = 0.6) -> RecognitionResult:
        self._load_employees()

        is_unknown_sim = random.random() < 0.5  # 50% chance to be unknown

        if is_unknown_sim or not self._employees:
            # Simulate unknown person
            try:
                from app.database import SessionLocal
                from app.models.employee import Employee
                db = SessionLocal()
                unknown_count = db.query(Employee).filter(Employee.name.like("Unknown Person%")).count()
                new_emp = Employee(
                    employee_code=f"UNK-{unknown_count + 1:03d}",
                    name=f"Unknown Person {unknown_count + 1}",
                    department="Unknown",
                    designation="Unknown",
                )
                db.add(new_emp)
                db.commit()
                db.refresh(new_emp)
                
                emp_id = str(new_emp.id)
                emp_name = new_emp.name
                
                # Add to local cache so we can use it again
                self._employees.append({"id": emp_id, "name": emp_name})
                db.close()
            except Exception as e:
                print(f"[SimpleRecognizer] Failed to create unknown person: {e}")
                if self._employees:
                    emp = self._employees[0]
                    emp_id = emp["id"]
                    emp_name = emp["name"]
                else:
                    return None # Critical failure
        else:
            emp = self._employees[self._assign_index % len(self._employees)]
            self._assign_index += 1
            emp_id = emp["id"]
            emp_name = emp["name"]

        return RecognitionResult(
            frame_number=0,
            timestamp_sec=0.0,
            employee_id=emp_id,
            employee_name=emp_name,
            confidence=round(random.uniform(0.82, 0.98), 2),
            embedding=np.random.randn(512).astype(np.float32),
            face_image_path="",
            bbox=face.bbox,
        )

    def register_face(self, employee_id: str, face: FaceDetection) -> bool:
        # Not implemented in stub
        return False
