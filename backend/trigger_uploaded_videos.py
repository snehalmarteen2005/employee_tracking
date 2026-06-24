import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.employee import Employee
from app.models.user import User
from app.models.video import Video, VideoJob
from app.database import SessionLocal
from app.celery_app import process_video_task

db = SessionLocal()
uploaded_videos = db.query(Video).filter(Video.status == "uploaded").all()
for v in uploaded_videos:
    print(f"Dispatching task for: {v.filename} ({v.id})")
    process_video_task.delay(str(v.id))
db.close()
