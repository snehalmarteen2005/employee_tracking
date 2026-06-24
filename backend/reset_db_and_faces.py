import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.employee import Employee, FaceEmbedding
from app.models.video import Video, VideoJob
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog
from app.database import SessionLocal

db = SessionLocal()
print("Deleting attendance records...")
db.query(AttendanceRecord).delete()
print("Deleting tracking logs...")
db.query(TrackingLog).delete()
print("Deleting face embeddings...")
db.query(FaceEmbedding).delete()
print("Deleting employees...")
db.query(Employee).delete()
print("Deleting video jobs...")
db.query(VideoJob).delete()
print("Deleting videos...")
db.query(Video).delete()
db.commit()
print("Database cleared!")

registry_path = "storage/face_db/registry.json"
if os.path.exists(registry_path):
    os.remove(registry_path)
    print("Deleted registry.json")
    
import glob
for f in glob.glob("storage/faces/*.jpg"):
    os.remove(f)
print("Cleared storage/faces")

for f in glob.glob("storage/face_db/embeddings/*.npy"):
    os.remove(f)
print("Cleared storage/face_db/embeddings")
