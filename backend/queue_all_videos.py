import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.employee import Employee
from app.models.user import User
from app.models.video import Video
from app.database import SessionLocal
from app.celery_app import process_video_task

db = SessionLocal()
videos_dir = "storage/videos"
if not os.path.exists(videos_dir):
    videos_dir = "../storage/videos"

files = [f for f in os.listdir(videos_dir) if f.endswith(".mp4") and f != "generate_me_a_video_with_emp.mp4"]

user = db.query(User).first()
if not user:
    print("No user found in DB.")
    sys.exit(1)

for f in files:
    existing = db.query(Video).filter(Video.filename == f).first()
    if not existing:
        vpath = os.path.join("../storage/videos", f)
        video = Video(
            uploaded_by=user.id,
            filename=f,
            file_path=vpath,
            status="uploaded"
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        print(f"Dispatched task for {f} (ID: {video.id})")
        process_video_task.delay(str(video.id))
print("Done dispatching.")
