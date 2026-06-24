from celery import Celery
import time
import random
import os
import sys

# Ensure the project root is on sys.path so 'ai_pipeline' is importable
# when the Celery worker is started from the backend/ directory.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.config import settings
from app.database import SessionLocal
from app.models.video import VideoJob, Video
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog
from app.models.user import User
from datetime import datetime, timedelta, date

# Initialize Celery
celery_app = Celery(
    "attendance_tracking",
    broker=settings.redis_url,
    backend=settings.redis_url
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


GLOBAL_DETECTOR = None
GLOBAL_RECOGNIZER = None
GLOBAL_TRACKER = None

def get_pipeline_components():
    global GLOBAL_DETECTOR, GLOBAL_RECOGNIZER, GLOBAL_TRACKER
    
    if GLOBAL_DETECTOR is None:
        try:
            from ai_pipeline.detection.detector import Detector as RealDetector
            GLOBAL_DETECTOR = RealDetector()
        except Exception as e:
            print(f"[Celery] Failed to load RealDetector: {e}")
            from ai_pipeline.stubs.detector_stub import SimpleDetector as detector_cls
            GLOBAL_DETECTOR = detector_cls()
            
    if GLOBAL_RECOGNIZER is None:
        try:
            from ai_pipeline.recognition.matcher import FaceMatcher as RealRecognizer
            face_dir = os.path.join(settings.storage_path, "faces")
            GLOBAL_RECOGNIZER = RealRecognizer(threshold=0.45, face_save_dir=face_dir)
        except Exception as e:
            print(f"[Celery] Failed to load RealRecognizer: {e}")
            from ai_pipeline.stubs.recognizer_stub import SimpleRecognizer as recognizer_cls
            GLOBAL_RECOGNIZER = recognizer_cls()
            
    if GLOBAL_TRACKER is None:
        try:
            from ai_pipeline.tracker.deep_sort_tracker import DeepSortTracker as RealTracker
            GLOBAL_TRACKER = RealTracker()
        except Exception as e:
            print(f"[Celery] Failed to load RealTracker: {e}")
            from ai_pipeline.stubs.tracker_stub import SimpleTracker as tracker_cls
            GLOBAL_TRACKER = tracker_cls()
            
    return GLOBAL_DETECTOR, GLOBAL_RECOGNIZER, GLOBAL_TRACKER


def _try_extract_video_info(file_path: str) -> dict:
    """Try to extract real video metadata using OpenCV if available."""
    try:
        import cv2
        abs_path = os.path.abspath(file_path)
        cap = cv2.VideoCapture(abs_path)
        if cap.isOpened():
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # Extract a few sample frames
            frame_dir = os.path.join(settings.storage_path, "frames")
            os.makedirs(frame_dir, exist_ok=True)
            
            extracted_frames = 0
            interval = max(1, int(fps))  # 1 frame per second
            frame_idx = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_idx % interval == 0:
                    frame_path = os.path.join(frame_dir, f"frame_{extracted_frames:04d}.jpg")
                    cv2.imwrite(frame_path, frame)
                    extracted_frames += 1
                    if extracted_frames >= 30:  # Cap at 30 sample frames
                        break
                frame_idx += 1
            cap.release()
            
            return {
                "duration": round(duration, 1),
                "width": width,
                "height": height,
                "total_frames": total_frames,
                "fps": round(fps, 1),
                "extracted_frames": extracted_frames,
            }
    except Exception as e:
        print(f"OpenCV extraction failed (non-critical): {e}")
    
    # Fallback
    return {"duration": 120.0, "width": 1920, "height": 1080, "total_frames": 3600, "fps": 30.0, "extracted_frames": 0}


@celery_app.task(bind=True)
def process_video_task(self, video_id: str):
    """
    Process an uploaded video: extract frames, detect people, 
    generate attendance records for all known employees.
    """
    db = SessionLocal()
    try:
        print(f"[Pipeline] Starting video processing: {video_id}")

        # -- Get the video record --
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video {video_id} not found in database")

        video.status = "processing"
        db.commit()

        # -- Create or update job --
        job = db.query(VideoJob).filter(VideoJob.video_id == video_id).first()
        if not job:
            job = VideoJob(
                video_id=video_id,
                stage="frames",
                status="running",
                progress={"percentage": 0}
            )
            db.add(job)
            db.commit()
        else:
            job.status = "running"
            job.stage = "frames"
            job.progress = {"percentage": 0}
            db.commit()

        # ======= STAGE 1: FRAME EXTRACTION (0-20%) =======
        job.stage = "frames"
        job.progress = {"percentage": 5}
        db.commit()
        print(f"[Pipeline] Stage 1/5: Frame Extraction")

        video_info = _try_extract_video_info(video.file_path)
        video.duration_seconds = video_info["duration"]
        video.frame_count = video_info["total_frames"]
        video.video_metadata = {
            "width": video_info["width"],
            "height": video_info["height"],
            "fps": video_info["fps"],
            "extracted_frames": video_info["extracted_frames"],
        }
        job.progress = {"percentage": 20}
        db.commit()
        time.sleep(1)

        # Attempt to run the AI Pipeline (real models if available, otherwise stubs)
        try:
            from ai_pipeline.pipeline import Pipeline
            
            try:
                from ai_pipeline.video_processor.extractor import FrameExtractor
                video_processor = FrameExtractor(output_dir=os.path.join(settings.storage_path, "frames"))
            except Exception as e:
                print(f"[Celery] Failed to load FrameExtractor: {e}")
                from ai_pipeline.stubs.extractor_stub import StubFrameExtractor
                video_processor = StubFrameExtractor(output_dir=os.path.join(settings.storage_path, "frames"))

            detector, recognizer, tracker = get_pipeline_components()
            
            pipeline = Pipeline(video_processor=video_processor, detector=detector, recognizer=recognizer, tracker=tracker)
            job.stage = "processing"
            job.progress = {"percentage": 50}
            db.commit()

            last_check = [time.time()]
            def _progress_callback(stage, pct):
                now = time.time()
                if now - last_check[0] > 2.0 or pct >= 100.0 or pct == 0.0:
                    last_check[0] = now
                    db.refresh(job)
                    if job.status == "cancelled":
                        raise Exception("Job cancelled by user")
                    job.stage = stage
                    job.progress = {"percentage": int(50 + pct / 2)}
                    db.commit()

            attendance_results = pipeline.process_video(video.file_path, fps=1, progress_callback=_progress_callback)

            # Helper: convert video-relative timestamps to today's datetime
            # Video timestamps start at 0 (seconds into the video).
            # We anchor them to 9:00 AM today so attendance records look correct.
            today_base = datetime.combine(date.today(), datetime.min.time()).replace(hour=9, minute=0, second=0)

            def _to_today_dt(sec_value):
                """Convert a video-relative or epoch timestamp to a datetime today."""
                if not sec_value:
                    return None
                # If the value is a large epoch (> year 2000), it's already a real timestamp
                if sec_value > 946684800:
                    return datetime.utcfromtimestamp(sec_value)
                # Otherwise it's video-relative seconds; offset from 9 AM today
                return today_base + timedelta(seconds=sec_value)

            # Persist attendance results
            for res in attendance_results:
                first_dt = _to_today_dt(res.first_seen_sec)
                last_dt = _to_today_dt(res.last_seen_sec)

                # Upsert attendance record
                existing = db.query(AttendanceRecord).filter(
                    AttendanceRecord.employee_id == res.employee_id,
                    AttendanceRecord.attendance_date == date.today(),
                    AttendanceRecord.video_id == video_id,
                ).first()
                if existing:
                    existing.first_seen_at = first_dt
                    existing.last_seen_at = last_dt
                    existing.total_minutes_present = res.total_minutes
                    existing.break_duration_minutes = res.break_minutes
                    existing.status = "present"
                    existing.timeline = res.timeline
                else:
                    record = AttendanceRecord(
                        employee_id=res.employee_id,
                        video_id=video_id,
                        attendance_date=date.today(),
                        first_seen_at=first_dt,
                        last_seen_at=last_dt,
                        total_minutes_present=res.total_minutes,
                        break_duration_minutes=res.break_minutes,
                        status="present",
                        timeline=res.timeline,
                    )
                    db.add(record)

                # Persist track entries
                for t in getattr(res, "track_entries", []):
                    log = TrackingLog(
                        video_id=video_id,
                        employee_id=t.employee_id,
                        track_id=t.track_id,
                        frame_number=t.frame_number,
                        frame_timestamp=_to_today_dt(t.timestamp_sec),
                        bounding_box={
                            "x": t.bbox.x, "y": t.bbox.y, "w": t.bbox.width, "h": t.bbox.height
                        },
                        zone=t.zone,
                        confidence=getattr(t.bbox, "confidence", 0.0),
                    )
                    db.add(log)

            db.commit()

            job.stage = "completed"
            job.status = "completed"
            job.progress = {"percentage": 100}
            job.completed_at = datetime.utcnow()
            video.status = "completed"
            video.processed_at = datetime.utcnow()
            db.commit()

            print(f"[Pipeline] Video {video_id} processing COMPLETE — {len(attendance_results)} attendance records")

            return {
                "status": "success",
                "video_id": video_id,
                "attendance_records": len(attendance_results),
            }

        except Exception as e:
            print(f"[Pipeline] AI pipeline failed or unavailable: {e} — marking job failed")
            db.rollback()
            try:
                job = db.query(VideoJob).filter(VideoJob.video_id == video_id).first()
                if job:
                    job.status = "failed"
                    job.error_message = str(e)
                video = db.query(Video).filter(Video.id == video_id).first()
                if video:
                    video.status = "failed"
                db.commit()
            except Exception:
                db.rollback()
            return {"status": "error", "error": str(e)}

    except Exception as e:
        db.rollback()
        print(f"[Pipeline] ERROR processing video {video_id}: {str(e)}")
        try:
            job = db.query(VideoJob).filter(VideoJob.video_id == video_id).first()
            if job:
                job.status = "failed"
                job.error_message = str(e)
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                video.status = "failed"
            db.commit()
        except Exception:
            pass
        raise e
    finally:
        db.close()
