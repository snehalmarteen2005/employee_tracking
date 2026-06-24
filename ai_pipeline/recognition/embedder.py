"""
Face Embedder — Member 5's module.

Uses InsightFace's ArcFace recognition model to generate 512-dimensional
face embeddings from pre-aligned 112×112 BGR face crops produced by
Member 4's face detector.
"""

import logging
from typing import Optional

import cv2
import numpy as np
# pyrefly: ignore [missing-import]
from insightface.app import FaceAnalysis

from ai_pipeline.interfaces import FaceDetection

logger = logging.getLogger(__name__)


class FaceEmbedder:
    """Generate face embeddings using InsightFace ArcFace.

    This class loads only the *recognition* sub-model from InsightFace's
    ``buffalo_l`` model pack.  Member 4's face detector loads the same
    pack with ``allowed_modules=["detection"]``, so the two coexist
    without conflict.

    The primary embedding path uses ``FaceAnalysis.get()`` which
    re-detects the face inside the crop and then extracts the embedding.
    If re-detection fails (e.g., the crop is too tightly framed), a
    fallback path feeds the pre-aligned crop directly into the ArcFace
    model.
    """

    def __init__(self, model_name: str = "buffalo_l") -> None:
        """Initialise the face embedder.

        Args:
            model_name: InsightFace model pack to load.  ``"buffalo_l"``
                contains ArcFace-R100 which produces 512-d embeddings.
        """
        self.model_name: str = model_name
        self._model: Optional[FaceAnalysis] = None
        self._load_model()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate_embedding(self, face: FaceDetection) -> np.ndarray:
        """Generate a 512-dimensional embedding vector from a face image.

        The method first attempts InsightFace's standard ``get()``
        pipeline (which re-detects and aligns internally).  If that
        finds no face in the crop — which can happen when the crop is
        already tightly aligned — it falls back to direct model
        inference on the raw 112×112 image.

        Args:
            face: A ``FaceDetection`` object whose ``face_crop``
                attribute holds a 112×112 BGR NumPy image.

        Returns:
            A normalised ``np.ndarray`` of shape ``(512,)``.

        Raises:
            ValueError: If the face crop is missing or empty.
            RuntimeError: If embedding generation fails entirely.
        """
        # --- Input validation ---
        if face is None:
            raise ValueError("FaceDetection object is None")

        if face.face_crop is None or face.face_crop.size == 0:
            raise ValueError(
                "face.face_crop is missing or empty — cannot generate embedding"
            )

        crop: np.ndarray = face.face_crop
        logger.debug(
            "Generating embedding for face crop of shape %s", crop.shape
        )

        # --- Primary path: FaceAnalysis.get() ---
        embedding = self._embedding_via_faceanalysis(crop)
        if embedding is not None:
            return self._normalize(embedding)

        # --- Fallback: direct ArcFace model inference ---
        logger.debug(
            "FaceAnalysis.get() found no face in crop — falling back to "
            "direct ArcFace inference"
        )
        embedding = self._embedding_via_direct_inference(crop)
        if embedding is not None:
            return self._normalize(embedding)

        raise RuntimeError(
            "Failed to generate face embedding via both primary and "
            "fallback paths"
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_model(self) -> None:
        """Load the InsightFace recognition model."""
        try:
            self._model = FaceAnalysis(
                name=self.model_name,
                allowed_modules=["recognition", "detection"],
            )
            # ctx_id=-1 → CPU; set det_size for the internal detector
            self._model.prepare(ctx_id=-1, det_size=(160, 160))
            logger.info(
                "InsightFace recognition model '%s' loaded successfully",
                self.model_name,
            )
        except Exception as exc:
            logger.error(
                "Failed to load InsightFace model '%s': %s",
                self.model_name,
                exc,
            )
            raise RuntimeError(
                f"Could not load InsightFace model '{self.model_name}': {exc}"
            ) from exc

    def _embedding_via_faceanalysis(
        self, crop: np.ndarray
    ) -> Optional[np.ndarray]:
        """Try to extract an embedding using FaceAnalysis.get().

        Args:
            crop: BGR image (ideally 112×112 aligned face).

        Returns:
            Raw 512-d embedding vector, or ``None`` if no face was
            detected inside the crop.
        """
        if self._model is None:
            return None

        try:
            # Pad the crop slightly so InsightFace's internal detector
            # can find the face more reliably.
            padded = self._pad_crop(crop, pad_ratio=0.25)
            faces = self._model.get(padded)

            if faces and len(faces) > 0:
                # Take the highest-confidence detection
                best_face = max(faces, key=lambda f: getattr(f, "det_score", 0.0))
                embedding = best_face.embedding
                if embedding is not None and embedding.size > 0:
                    return embedding.astype(np.float32)

        except Exception as exc:
            logger.debug("FaceAnalysis.get() raised: %s", exc)

        return None

    def _embedding_via_direct_inference(
        self, crop: np.ndarray
    ) -> Optional[np.ndarray]:
        """Directly feed a pre-aligned crop to the ArcFace model.

        This bypass path avoids the re-detection step and assumes the
        input is already a correctly aligned 112×112 face image.

        Args:
            crop: 112×112 BGR aligned face image.

        Returns:
            Raw 512-d embedding, or ``None`` on failure.
        """
        if self._model is None:
            return None

        try:
            # Look for the recognition model among loaded models
            rec_model = None
            for model in self._model.models.values():
                if hasattr(model, "get_feat") or hasattr(model, "get"):
                    # This is likely the recognition model
                    input_name = getattr(model, "input_name", None)
                    if input_name or hasattr(model, "get_feat"):
                        rec_model = model
                        break

            if rec_model is None:
                logger.debug("No recognition sub-model found for direct inference")
                return None

            # Prepare the crop: resize to 112×112 if needed, convert to
            # the blob format expected by ArcFace (NCHW, float32,
            # normalised to [0, 1] or as-is depending on model).
            aligned = crop
            if aligned.shape[:2] != (112, 112):
                aligned = cv2.resize(aligned, (112, 112))

            # Use the model's get_feat or __call__ interface
            if hasattr(rec_model, "get_feat"):
                # insightface recognition model expects (1, 3, 112, 112)
                blob = cv2.dnn.blobFromImage(
                    aligned,
                    scalefactor=1.0 / 127.5,
                    size=(112, 112),
                    mean=(127.5, 127.5, 127.5),
                    swapRB=True,
                )
                embedding = rec_model.get_feat(blob)
                if embedding is not None:
                    return embedding.flatten().astype(np.float32)

        except Exception as exc:
            logger.debug("Direct ArcFace inference failed: %s", exc)

        return None

    @staticmethod
    def _pad_crop(image: np.ndarray, pad_ratio: float = 0.25) -> np.ndarray:
        """Add a border around the face crop to aid re-detection.

        InsightFace's internal detector sometimes fails on tightly
        cropped faces.  Adding a small border of the image's average
        colour improves detection reliability.

        Args:
            image: Input BGR image.
            pad_ratio: Fraction of the image dimensions to add as
                padding on each side.

        Returns:
            Padded BGR image.
        """
        h, w = image.shape[:2]
        pad_h = int(h * pad_ratio)
        pad_w = int(w * pad_ratio)

        # Use the mean colour of the image edges for a natural-looking pad
        mean_colour = image.mean(axis=(0, 1)).astype(np.uint8).tolist()

        padded = cv2.copyMakeBorder(
            image,
            pad_h,
            pad_h,
            pad_w,
            pad_w,
            cv2.BORDER_CONSTANT,
            value=mean_colour,
        )
        return padded

    @staticmethod
    def _normalize(embedding: np.ndarray) -> np.ndarray:
        """L2-normalise an embedding vector.

        Args:
            embedding: Raw embedding vector.

        Returns:
            Unit-length embedding vector (L2 norm = 1).
        """
        norm: float = float(np.linalg.norm(embedding))
        if norm < 1e-10:
            logger.warning(
                "Embedding has near-zero norm (%.2e) — returning zero vector",
                norm,
            )
            return np.zeros(512, dtype=np.float32)
        return (embedding / norm).astype(np.float32)
