"""
Face Database — Member 5's module.

Provides an abstract interface for storing and retrieving face embeddings,
plus a concrete JSON-file-based implementation for standalone use.

Member 2 can replace JSONFaceDB with a PostgreSQL/pgvector-backed
implementation by extending BaseFaceDB.
"""

import json
import logging
import os
import uuid
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


# ============================================================
# Abstract Base — swap implementations without changing matcher
# ============================================================

class BaseFaceDB(ABC):
    """Abstract interface for face embedding storage.

    All concrete implementations (JSON file, PostgreSQL/pgvector, etc.)
    must implement these methods.
    """

    @abstractmethod
    def save_embedding(
        self,
        employee_id: str,
        employee_name: str,
        embedding: np.ndarray,
        face_image_path: str,
    ) -> str:
        """Persist a face embedding for an employee.

        Args:
            employee_id: Unique employee identifier.
            employee_name: Human-readable employee name.
            embedding: Normalized 512-d face embedding vector.
            face_image_path: Path to the saved face crop image.

        Returns:
            A unique record ID for this embedding entry.
        """
        ...

    @abstractmethod
    def get_all_embeddings(self) -> list[dict]:
        """Retrieve every stored embedding record.

        Returns:
            List of dicts, each containing at minimum:
                - employee_id (str)
                - employee_name (str)
                - embedding (np.ndarray)
                - face_image_path (str)
        """
        ...

    @abstractmethod
    def get_employee_embeddings(self, employee_id: str) -> list[np.ndarray]:
        """Retrieve all embeddings for a specific employee.

        Args:
            employee_id: The employee to look up.

        Returns:
            List of np.ndarray embedding vectors.
        """
        ...

    @abstractmethod
    def delete_embeddings(self, employee_id: str) -> int:
        """Delete all embedding records for an employee.

        Args:
            employee_id: The employee whose embeddings should be removed.

        Returns:
            Number of records deleted.
        """
        ...


# ============================================================
# Concrete Implementation — JSON file + .npy storage
# ============================================================

class JSONFaceDB(BaseFaceDB):
    """File-based face embedding store using JSON index + NumPy files.

    Directory layout::

        storage_dir/
        ├── registry.json          ← index of all records
        └── embeddings/
            ├── <uuid>.npy         ← individual embedding vectors
            └── ...

    This implementation is suitable for development, testing, and
    small-scale deployments. For production use with large employee
    databases, replace with a pgvector-backed implementation.
    """

    def __init__(self, storage_dir: str = "storage/face_db") -> None:
        """Initialise the JSON face database.

        Args:
            storage_dir: Root directory for the registry file and
                embedding .npy files. Created automatically if it
                does not exist.
        """
        self.storage_dir: Path = Path(storage_dir).resolve()
        self.embeddings_dir: Path = self.storage_dir / "embeddings"
        self.registry_path: Path = self.storage_dir / "registry.json"

        # Ensure directories exist
        self.embeddings_dir.mkdir(parents=True, exist_ok=True)

        # Load or initialise the registry
        self._registry: list[dict] = self._load_registry()
        logger.info(
            "JSONFaceDB initialised — %d records loaded from %s",
            len(self._registry),
            self.registry_path,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def save_embedding(
        self,
        employee_id: str,
        employee_name: str,
        embedding: np.ndarray,
        face_image_path: str,
    ) -> str:
        """Persist a face embedding to disk.

        Args:
            employee_id: Unique employee identifier.
            employee_name: Human-readable employee name.
            embedding: Normalized 512-d embedding vector.
            face_image_path: Path to the corresponding face crop image.

        Returns:
            The unique record ID assigned to this entry.
        """
        record_id: str = uuid.uuid4().hex

        # Save the raw embedding vector as a .npy file
        npy_path: Path = self.embeddings_dir / f"{record_id}.npy"
        np.save(str(npy_path), embedding)

        # Append to the in-memory registry
        record: dict = {
            "record_id": record_id,
            "employee_id": employee_id,
            "employee_name": employee_name,
            "face_image_path": face_image_path,
        }
        self._registry.append(record)

        # Flush to disk
        self._save_registry()

        logger.info(
            "Saved embedding for employee %s (%s) — record %s",
            employee_id,
            employee_name,
            record_id,
        )
        return record_id

    def get_all_embeddings(self) -> list[dict]:
        """Load all embedding records, hydrating vectors from .npy files.

        Returns:
            List of dicts with keys: employee_id, employee_name,
            embedding (np.ndarray), face_image_path.
        """
        results: list[dict] = []
        for record in self._registry:
            try:
                npy_path = self.embeddings_dir / f"{record['record_id']}.npy"
                embedding: np.ndarray = np.load(str(npy_path))
                results.append({
                    "employee_id": record["employee_id"],
                    "employee_name": record["employee_name"],
                    "embedding": embedding,
                    "face_image_path": record["face_image_path"],
                })
            except FileNotFoundError:
                logger.warning(
                    "Embedding file missing for record %s (employee %s) — skipping",
                    record.get("record_id", "?"),
                    record.get("employee_id", "?"),
                )
            except Exception as exc:
                logger.error(
                    "Failed to load embedding for record %s: %s",
                    record.get("record_id", "?"),
                    exc,
                )
        return results

    def get_employee_embeddings(self, employee_id: str) -> list[np.ndarray]:
        """Retrieve all embeddings for a specific employee.

        Args:
            employee_id: The employee to look up.

        Returns:
            List of np.ndarray embedding vectors.
        """
        embeddings: list[np.ndarray] = []
        for record in self._registry:
            if record["employee_id"] != employee_id:
                continue
            try:
                npy_path = self.embeddings_dir / f"{record['record_id']}.npy"
                embedding: np.ndarray = np.load(str(npy_path))
                embeddings.append(embedding)
            except FileNotFoundError:
                logger.warning(
                    "Embedding file missing for record %s — skipping",
                    record.get("record_id", "?"),
                )
            except Exception as exc:
                logger.error(
                    "Failed to load embedding for record %s: %s",
                    record.get("record_id", "?"),
                    exc,
                )
        return embeddings

    def delete_embeddings(self, employee_id: str) -> int:
        """Delete all records and .npy files for an employee.

        Args:
            employee_id: The employee whose embeddings should be removed.

        Returns:
            Number of records deleted.
        """
        to_keep: list[dict] = []
        deleted: int = 0

        for record in self._registry:
            if record["employee_id"] == employee_id:
                # Remove the .npy file from disk
                npy_path = self.embeddings_dir / f"{record['record_id']}.npy"
                try:
                    if npy_path.exists():
                        npy_path.unlink()
                except OSError as exc:
                    logger.warning("Could not delete %s: %s", str(npy_path), exc)
                deleted += 1
            else:
                to_keep.append(record)

        self._registry = to_keep
        self._save_registry()

        logger.info("Deleted %d embedding(s) for employee %s", deleted, employee_id)
        return deleted

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_registry(self) -> list[dict]:
        """Load the JSON registry from disk, or return an empty list."""
        if not self.registry_path.exists():
            return []
        try:
            with open(self.registry_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, list):
                return data
            logger.warning("Registry file has unexpected format — resetting")
            return []
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to load registry: %s — starting fresh", exc)
            return []

    def _save_registry(self) -> None:
        """Flush the in-memory registry to disk as JSON."""
        try:
            with open(self.registry_path, "w", encoding="utf-8") as fh:
                json.dump(self._registry, fh, indent=2, ensure_ascii=False)
        except OSError as exc:
            logger.error("Failed to save registry to %s: %s", self.registry_path, exc)
