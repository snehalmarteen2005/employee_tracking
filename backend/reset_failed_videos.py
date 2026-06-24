import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.employee import Employee
from app.models.user import User
from app.models.employee import Employee
from app.models.user import User
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog
from app.models.video import Video, VideoJob
from app.database import SessionLocal

db = SessionLocal()
print("Resetting failed videos...")
failed_videos = db.query(Video).filter(Video.status == "failed").all()
for v in failed_videos:
    v.status = "uploaded"
    db.query(VideoJob).filter(VideoJob.video_id == v.id).delete()
    
db.commit()
print("Done resetting failed videos!")
