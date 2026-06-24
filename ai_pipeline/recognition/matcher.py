"""
Face Matcher — Member 5's module.

Implements ``BaseRecognizer`` to provide face embedding comparison,
employee identification, and face registration.  Uses ``FaceEmbedder``
for embedding generation and ``BaseFaceDB`` for persistent storage.
"""

import logging
import os
import uuid
from typing import Optional

import cv2
import numpy as np

from ai_pipeline.interfaces import (
    BaseRecognizer,
    BoundingBox,
    FaceDetection,
    RecognitionResult,
)
from ai_pipeline.recognition.embedder import FaceEmbedder
from ai_pipeline.recognition.face_db import BaseFaceDB

logger = logging.getLogger(__name__)


class FaceMatcher(BaseRecognizer):
    """Match detected faces against known employee embeddings.

    This is the top-level recognition class injected into the
    ``Pipeline`` as the ``recognizer`` component.  It orchestrates:

    1. Embedding generation  (via ``FaceEmbedder``)
    2. Cosine-similarity matching against the employee database
    3. Employee identification with confidence scoring
    4. New face registration as "Unknown" for manual naming later

    Example::

        matcher = FaceMatcher(threshold=0.6)
        result = matcher.identify_employee(face_detection)
        print(result.employee_id, result.confidence)
    """

    def __init__(
        self,
        threshold: float = 0.6,
        model_name: str = "buffalo_l",
        face_db: Optional[BaseFaceDB] = None,
        face_save_dir: str = "storage/faces",
    ) -> None:
        self.threshold: float = threshold
        self.face_save_dir: str = face_save_dir

        # Sub-components
        self.embedder: FaceEmbedder = FaceEmbedder(model_name=model_name)

        # Use PostgresFaceDB by default instead of JSONFaceDB
        if face_db is not None:
            self.face_db: BaseFaceDB = face_db
        else:
            try:
                from ai_pipeline.recognition.postgres_face_db import PostgresFaceDB
                self.face_db = PostgresFaceDB()
            except Exception as exc:
                logger.warning("Could not init PostgresFaceDB (%s), falling back to JSONFaceDB", exc)
                from ai_pipeline.recognition.face_db import JSONFaceDB
                self.face_db = JSONFaceDB()

        # Ensure face save directory exists
        os.makedirs(self.face_save_dir, exist_ok=True)

        # Counter for naming unknown persons
        self._unknown_counter = 0

        logger.info(
            "FaceMatcher initialised — threshold=%.2f, model=%s",
            self.threshold,
            model_name,
        )

    # ------------------------------------------------------------------
    # BaseRecognizer interface implementation
    # ------------------------------------------------------------------

    def generate_embedding(self, face: FaceDetection) -> np.ndarray:
        """Generate a 512-d embedding vector from a face image."""
        return self.embedder.generate_embedding(face)

    def identify_employee(
        self, face: FaceDetection, threshold: float = 0.6
    ) -> RecognitionResult:
        """Match a face against the employee database.

        If no match is found, creates a new "Unknown" employee in the
        database so the user can later assign a real name via the UI.
        """
        effective_threshold: float = (
            threshold if threshold != 0.6 else self.threshold
        )

        # --- Step 1: Generate embedding ---
        try:
            embedding: np.ndarray = self.generate_embedding(face)
        except (ValueError, RuntimeError) as exc:
            logger.warning("Embedding generation failed: %s — returning unknown", exc)
            return self._make_unknown_result(
                face=face,
                embedding=np.zeros(512, dtype=np.float32),
            )

        # --- Step 2: Save face crop to disk ---
        face_image_path: str = self._save_face_crop(face.face_crop)

        # --- Step 3: Load known embeddings ---
        known_records: list[dict] = self.face_db.get_all_embeddings()

        if not known_records:
            logger.debug("Face DB is empty — will register as unknown")

        # --- Step 4: Find best match ---
        best_score: float = -1.0
        best_record: Optional[dict] = None

        for record in known_records:
            known_embedding: np.ndarray = record["embedding"]
            score: float = self.compare_embeddings(embedding, known_embedding)
            if score > best_score:
                best_score = score
                best_record = record

        # --- Step 5: Apply threshold ---
        if best_record is not None and best_score >= effective_threshold:
            logger.info(
                "Identified employee %s (%s) with confidence %.3f",
                best_record["employee_id"],
                best_record["employee_name"],
                best_score,
            )
            return RecognitionResult(
                frame_number=0,
                timestamp_sec=0.0,
                employee_id=best_record["employee_id"],
                employee_name=best_record["employee_name"],
                confidence=float(best_score),
                embedding=embedding,
                face_image_path=face_image_path,
                bbox=face.bbox,
            )

        # --- No match above threshold — register as Unknown ---
        logger.info(
            "No match above threshold %.2f (best was %.3f) — registering as Unknown",
            effective_threshold,
            best_score,
        )
        new_employee_id = self._create_unknown_employee(
            embedding=embedding,
            face_image_path=face_image_path,
        )

        if new_employee_id:
            self._unknown_counter += 1
            return RecognitionResult(
                frame_number=0,
                timestamp_sec=0.0,
                employee_id=new_employee_id,
                employee_name=f"Unknown Person {self._unknown_counter}",
                confidence=float(best_score) if best_score >= 0 else 0.0,
                embedding=embedding,
                face_image_path=face_image_path,
                bbox=face.bbox,
            )

        return self._make_unknown_result(
            face=face,
            embedding=embedding,
            face_image_path=face_image_path,
            confidence=float(best_score) if best_score >= 0 else 0.0,
        )

    def _create_unknown_employee(
        self,
        embedding: np.ndarray,
        face_image_path: str,
    ) -> Optional[str]:
        """Create a new 'Unknown' Employee in the database and save their embedding."""
        try:
            import sys, os
            sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'backend')))
            from app.database import SessionLocal
            from app.models.employee import Employee, FaceEmbedding

            db = SessionLocal()
            try:
                self._unknown_counter += 1
                unknown_name = f"Unknown Person {self._unknown_counter}"
                unknown_code = f"UNK-{uuid.uuid4().hex[:8].upper()}"

                # Convert face_image_path to a relative URL path for the API
                relative_path = ""
                if face_image_path:
                    # Extract just the filename from the absolute path
                    filename = os.path.basename(face_image_path)
                    relative_path = f"/static/faces/{filename}"

                employee = Employee(
                    employee_code=unknown_code,
                    name=unknown_name,
                    department="Unassigned",
                    designation="Unknown",
                    profile_image_path=relative_path,
                    is_active=True,
                )
                db.add(employee)
                db.flush()  # Get the ID

                # Save embedding to the face_embeddings table
                fe = FaceEmbedding(
                    employee_id=employee.id,
                    face_image_path=relative_path,
                    embedding_vector=embedding.tolist(),
                    confidence_score="1.0",
                )
                db.add(fe)
                db.commit()

                emp_id = str(employee.id)
                logger.info("Created Unknown employee: %s (%s)", unknown_name, emp_id)

                # Invalidate the face_db cache so next lookup picks up the new record
                if hasattr(self.face_db, '_cache'):
                    setattr(self.face_db, '_cache', None)

                # Decrement counter since we incremented in the method
                self._unknown_counter -= 1
                return emp_id

            except Exception as exc:
                db.rollback()
                logger.error("Failed to create unknown employee: %s", exc)
                self._unknown_counter -= 1
                return None
            finally:
                db.close()

        except Exception as exc:
            logger.error("Failed to import database models: %s", exc)
            self._unknown_counter -= 1
            return None

    def register_face(
        self,
        employee_id: str,
        face: FaceDetection,
        employee_name: str = "",
    ) -> bool:
        """Register a new face embedding for an employee."""
        if not employee_id:
            logger.error("Cannot register face: employee_id is empty")
            return False

        name: str = employee_name if employee_name else employee_id

        try:
            embedding: np.ndarray = self.generate_embedding(face)
            face_image_path: str = self._save_face_crop(face.face_crop)

            record_id: str = self.face_db.save_embedding(
                employee_id=employee_id,
                employee_name=name,
                embedding=embedding,
                face_image_path=face_image_path,
            )

            logger.info(
                "Registered face for employee %s (%s) — record %s",
                employee_id,
                name,
                record_id,
            )
            return True

        except Exception as exc:
            logger.error(
                "Failed to register face for employee %s: %s",
                employee_id,
                exc,
            )
            return False

    # ------------------------------------------------------------------
    # Embedding comparison
    # ------------------------------------------------------------------

    def compare_embeddings(
        self, embedding1: np.ndarray, embedding2: np.ndarray
    ) -> float:
        """Calculate cosine similarity between two embedding vectors."""
        if embedding1 is None or embedding2 is None:
            return 0.0
        if embedding1.size == 0 or embedding2.size == 0:
            return 0.0

        norm1: float = float(np.linalg.norm(embedding1))
        norm2: float = float(np.linalg.norm(embedding2))

        if norm1 < 1e-10 or norm2 < 1e-10:
            return 0.0

        similarity: float = float(
            np.dot(embedding1, embedding2) / (norm1 * norm2)
        )
        return float(np.clip(similarity, 0.0, 1.0))

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _make_unknown_result(
        self,
        face: FaceDetection,
        embedding: np.ndarray,
        face_image_path: str = "",
        confidence: float = 0.0,
    ) -> RecognitionResult:
        """Build a ``RecognitionResult`` for an unrecognised face."""
        if not face_image_path and face.face_crop is not None and face.face_crop.size > 0:
            face_image_path = self._save_face_crop(face.face_crop)

        return RecognitionResult(
            frame_number=0,
            timestamp_sec=0.0,
            employee_id=None,
            employee_name=None,
            confidence=confidence,
            embedding=embedding,
            face_image_path=face_image_path,
            bbox=face.bbox,
        )

    def _save_face_crop(self, face_crop: np.ndarray) -> str:
        """Save a face crop image to disk and return the file path."""
        if face_crop is None or face_crop.size == 0:
            return ""

        try:
            filename: str = f"face_{uuid.uuid4().hex}.jpg"
            filepath: str = os.path.abspath(
                os.path.join(self.face_save_dir, filename)
            )
            success: bool = cv2.imwrite(filepath, face_crop)
            if success:
                return filepath
            logger.warning("cv2.imwrite returned False for %s", filepath)
        except Exception as exc:
            logger.error("Failed to save face crop: %s", exc)

        return ""
