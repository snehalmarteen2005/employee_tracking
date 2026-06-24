import requests
import uuid
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal
from app.models.user import User
from app.models.video import Video
import time

def setup_test_data():
    db = SessionLocal()
    
    # 1. Create a dummy user if not exists
    user = db.query(User).filter(User.email == "test@example.com").first()
    if not user:
        user = User(
            email="test@example.com",
            hashed_password="fakehash",
            full_name="Test User",
            role="admin"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
    # 2. Create a dummy video entry
    video = Video(
        uploaded_by=user.id,
        filename="test_video.mp4",
        file_path="../storage/test_video.mp4",
        duration_seconds=10.5,
        frame_count=240,
        status="uploaded"
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    
    db.close()
    return video.id

def test_system():
    print("1. Creating test data in the database...")
    video_id = setup_test_data()
    print(f"   Created Video with ID: {video_id}")
    
    print("\n2. Triggering the AI Pipeline via the Backend API...")
    response = requests.post(f"http://127.0.0.1:8000/api/v1/videos/{video_id}/process")
    print(f"   API Response: {response.status_code}")
    print(f"   API Body: {response.json()}")
    
    print("\n3. Waiting for Celery background worker to process the video...")
    for i in range(15):
        time.sleep(1)
        print(".", end="", flush=True)
    print("\n\nCheck your backend terminal (or look at the database) to see the processing updates!")

if __name__ == "__main__":
    test_system()
