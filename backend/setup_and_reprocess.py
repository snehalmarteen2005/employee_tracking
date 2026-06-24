import sys
import os
import shutil

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.database import SessionLocal
from app.models.video import Video, VideoJob
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog

db = SessionLocal()

print("Deleting dummy queued videos...")
dummy_videos = db.query(Video).filter(Video.filename != "generate_me_a_video_with_emp.mp4").all()
for v in dummy_videos:
    db.query(AttendanceRecord).filter(AttendanceRecord.video_id == v.id).delete()
    db.query(TrackingLog).filter(TrackingLog.video_id == v.id).delete()
    db.query(VideoJob).filter(VideoJob.video_id == v.id).delete()
    db.delete(v)
db.commit()

print("Resetting real video...")
real_video = db.query(Video).filter(Video.filename == "generate_me_a_video_with_emp.mp4").first()
if real_video:
    real_video.status = "uploaded"
    db.query(AttendanceRecord).filter(AttendanceRecord.video_id == real_video.id).delete()
    db.query(TrackingLog).filter(TrackingLog.video_id == real_video.id).delete()
    db.commit()
    print("Real video reset.")

print("Clearing faces and face_db...")
faces_dir = os.path.join("storage", "faces")
if os.path.exists(faces_dir):
    shutil.rmtree(faces_dir)
os.makedirs(faces_dir, exist_ok=True)

face_db_dir = os.path.join("storage", "face_db")
if os.path.exists(face_db_dir):
    shutil.rmtree(face_db_dir)
os.makedirs(face_db_dir, exist_ok=True)

print("Cleanup complete!")
