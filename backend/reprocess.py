"""Re-process an existing video to generate today's attendance data."""
from app.database import SessionLocal
from app.models.video import Video
from app.models.attendance import AttendanceRecord
from app.models.employee import Employee
from app.models.tracking_log import TrackingLog
from app.models.user import User
from app.celery_app import process_video_task

db = SessionLocal()

# Check current state
videos = db.query(Video).all()
print(f"Videos in DB: {len(videos)}")

employees = db.query(Employee).all()
print(f"Employees in DB: {len(employees)}")
for e in employees:
    print(f"  {e.employee_code}: {e.name} ({e.department})")

attendance = db.query(AttendanceRecord).all()
print(f"Attendance Records: {len(attendance)}")

# Process the first completed/uploaded video to generate fresh attendance data
if videos:
    vid = videos[0]
    print(f"\nRe-processing video: {vid.filename} (id: {vid.id})")
    vid.status = "uploaded"
    db.commit()
    # Call the task directly (synchronous) instead of via celery
    result = process_video_task(str(vid.id))
    print(f"Result: {result}")
    
    # Check attendance records now
    attendance = db.query(AttendanceRecord).all()
    print(f"\nAttendance Records after processing: {len(attendance)}")
    for a in attendance:
        emp = db.query(Employee).filter(Employee.id == a.employee_id).first()
        print(f"  {emp.name if emp else 'Unknown'} - Date: {a.attendance_date} - Status: {a.status} - Minutes: {a.total_minutes_present}")
else:
    print("No videos found to process")

db.close()
