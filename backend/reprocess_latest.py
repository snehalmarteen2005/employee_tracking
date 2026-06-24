"""Reset failed/stuck videos and reprocess the latest one."""
import sys
import os
sys.path.insert(0, os.path.abspath('..'))

from app.database import SessionLocal
from app.models.video import Video, VideoJob
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog
from app.models.employee import Employee
from app.models.user import User

db = SessionLocal()

# Show current state
print(f"Employees in DB: {db.query(Employee).count()}")

# Get the latest video
v = db.query(Video).order_by(Video.uploaded_at.desc()).first()
if not v:
    print("No videos found!")
    db.close()
    sys.exit(1)

print(f"Reprocessing video: {v.id} ({v.filename}, status={v.status})")

# Reset it
v.status = "uploaded"
job = db.query(VideoJob).filter(VideoJob.video_id == v.id).first()
if job:
    db.delete(job)
db.commit()
print("Reset done. Triggering Celery task...")

from app.celery_app import process_video_task
task = process_video_task.delay(str(v.id))
print(f"Task dispatched: {task.id}")

db.close()
