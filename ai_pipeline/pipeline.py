"""
Pipeline Orchestrator — Chains all AI modules together.

This is invoked by the Celery worker when a video processing job is started.
"""

from ai_pipeline.interfaces import (
    FrameData,
    DetectionResult,
    RecognitionResult,
    TrackEntry,
    AttendanceResult,
    BaseVideoProcessor,
    BaseDetector,
    BaseRecognizer,
    BaseTracker,
)


class Pipeline:
    """Orchestrates the full video processing pipeline."""

    def __init__(
        self,
        video_processor: BaseVideoProcessor,
        detector: BaseDetector,
        recognizer: BaseRecognizer,
        tracker: BaseTracker,
    ):
        self.video_processor = video_processor
        self.detector = detector
        self.recognizer = recognizer
        self.tracker = tracker

    def process_video(self, video_path: str, fps: int = 1, progress_callback=None) -> list[AttendanceResult]:
        """
        Run the full pipeline on a video file.

        Steps:
            1. Extract frames (Member 3)
            2. Detect persons + faces in each frame (Member 4)
            3. Recognize/identify each face (Member 5)
            4. Track persons across frames (Member 6)
            5. Calculate attendance from tracks (Member 6)

        Args:
            video_path: Path to the video file.
            fps: Frames per second to extract.
            progress_callback: Optional callable(stage: str, progress: float)

        Returns:
            List of AttendanceResult, one per identified employee.
        """
        # Step 1: Frame Extraction
        if progress_callback:
            progress_callback("frames", 0.0)
        frames: list[FrameData] = self.video_processor.extract_frames(video_path, fps=fps)
        if progress_callback:
            progress_callback("frames", 100.0)

        # Step 2 + 3: Detection and Recognition per frame
        all_recognitions: list[RecognitionResult] = []
        all_tracks: list[TrackEntry] = []

        for i, frame in enumerate(frames):
            # Detect persons and faces
            detection: DetectionResult = self.detector.detect(frame)

            # Recognize each detected face
            frame_recognitions: list[RecognitionResult] = []
            for face in detection.faces:
                result = self.recognizer.identify_employee(face)
                result.frame_number = frame.frame_number
                result.timestamp_sec = frame.timestamp_sec
                frame_recognitions.append(result)

            all_recognitions.extend(frame_recognitions)

            # Update tracker with this frame's recognitions
            tracks = self.tracker.update(frame_recognitions)
            all_tracks.extend(tracks)

            if progress_callback:
                pct = ((i + 1) / len(frames)) * 100
                progress_callback("detection", pct)

        # Step 4: Calculate attendance from all tracks
        if progress_callback:
            progress_callback("attendance", 0.0)
        attendance: list[AttendanceResult] = self.tracker.calculate_attendance(all_tracks)
        if progress_callback:
            progress_callback("attendance", 100.0)

        return attendance
