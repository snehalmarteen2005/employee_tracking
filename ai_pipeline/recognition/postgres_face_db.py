"""
PostgreSQL-backed Face Database — replaces JSONFaceDB.

Stores face embeddings in the `face_embeddings` table with a JSON column
for the 512-d vector.  All records are linked to Employee records.
"""

import logging
import os
import sys
import uuid
from typing import Optional

import numpy as np

# Add backend directory to Python path for IDEs and static analysis
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from ai_pipeline.recognition.face_db import BaseFaceDB

from app.database import SessionLocal
from app.models.employee import Employee, FaceEmbedding

logger = logging.getLogger(__name__)


class PostgresFaceDB(BaseFaceDB):
    """Face embedding store backed by PostgreSQL.

    Uses the ``FaceEmbedding`` model to persist embeddings as JSON arrays
    in the database.  Requires an active SQLAlchemy ``SessionLocal`` factory.
    """

    def __init__(self) -> None:
        self._session_factory = None
        self._ensure_session_factory()
        self._cache: list[dict] | None = None
        logger.info("PostgresFaceDB initialised")

    def _ensure_session_factory(self):
        if self._session_factory is None:
            self._session_factory = SessionLocal

    def _get_db(self):
        self._ensure_session_factory()
        return self._session_factory()

    def save_embedding(
        self,
        employee_id: str,
        employee_name: str,
        embedding: np.ndarray,
        face_image_path: str,
    ) -> str:
        db = self._get_db()
        try:
            record_id = str(uuid.uuid4())
            fe = FaceEmbedding(
                id=uuid.UUID(record_id),
                employee_id=uuid.UUID(employee_id),
                face_image_path=face_image_path,
                embedding_vector=embedding.tolist(),
                confidence_score="1.0",
            )
            db.add(fe)
            db.commit()
            # Invalidate cache
            self._cache = None
            logger.info("Saved embedding to DB for employee %s (%s)", employee_id, employee_name)
            return record_id
        except Exception as exc:
            db.rollback()
            logger.error("Failed to save embedding to DB: %s", exc)
            raise
        finally:
            db.close()

    def get_all_embeddings(self) -> list[dict]:
        if self._cache is not None:
            return self._cache

        db = self._get_db()
        try:
            records = db.query(FaceEmbedding).join(Employee).filter(
                Employee.is_active == True
            ).all()

            results: list[dict] = []
            for rec in records:
                if rec.embedding_vector is None:
                    continue
                try:
                    embedding = np.array(rec.embedding_vector, dtype=np.float32)
                    results.append({
                        "employee_id": str(rec.employee_id),
                        "employee_name": rec.employee.name if rec.employee else "Unknown",
                        "embedding": embedding,
                        "face_image_path": rec.face_image_path or "",
                    })
                except Exception as exc:
                    logger.warning("Failed to load embedding %s: %s", rec.id, exc)

            self._cache = results
            logger.info("PostgresFaceDB loaded %d embeddings from database", len(results))
            return results
        finally:
            db.close()

    def get_employee_embeddings(self, employee_id: str) -> list[np.ndarray]:
        db = self._get_db()
        try:
            records = db.query(FaceEmbedding).filter(
                FaceEmbedding.employee_id == uuid.UUID(employee_id)
            ).all()
            embeddings = []
            for rec in records:
                if rec.embedding_vector:
                    embeddings.append(np.array(rec.embedding_vector, dtype=np.float32))
            return embeddings
        finally:
            db.close()

    def delete_embeddings(self, employee_id: str) -> int:
        db = self._get_db()
        try:
            count = db.query(FaceEmbedding).filter(
                FaceEmbedding.employee_id == uuid.UUID(employee_id)
            ).delete()
            db.commit()
            self._cache = None
            return count
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
