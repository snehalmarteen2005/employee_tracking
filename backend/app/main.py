"""FastAPI application entry point."""

import os
from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date

from app.config import settings
from app.database import get_db
from app.routers import auth, employees, videos, attendance, tracking, reports
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.video import Video
from app.models.tracking_log import TrackingLog
from app.models.user import User

app = FastAPI(
    title="Employee Tracking & Attendance System",
    description="AI-based employee tracking and attendance analytics API",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(employees.router, prefix="/api/v1/employees", tags=["Employees"])
app.include_router(videos.router, prefix="/api/v1/videos", tags=["Videos"])
app.include_router(attendance.router, prefix="/api/v1/attendance", tags=["Attendance"])
app.include_router(tracking.router, prefix="/api/v1/tracking", tags=["Tracking"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])

# Mount static files for face images
faces_dir = os.path.join(os.path.dirname(__file__), "..", "..", "storage", "faces")
os.makedirs(faces_dir, exist_ok=True)
app.mount("/static/faces", StaticFiles(directory=os.path.abspath(faces_dir)), name="faces")


@app.on_event("startup")
def cleanup_stuck_videos():
    from app.database import SessionLocal
    from app.models.video import VideoJob
    db = SessionLocal()
    try:
        # Mark all processing/uploaded videos as failed since we use BackgroundTasks now
        videos = db.query(Video).filter(Video.status.in_(["uploaded", "processing"])).all()
        for v in videos:
            v.status = "failed" # type: ignore
        
        jobs = db.query(VideoJob).filter(VideoJob.status.in_(["pending", "running"])).all()
        for j in jobs:
            j.status = "failed" # type: ignore
            j.error_message = "Cancelled due to server restart" # type: ignore
            
        db.commit()
    except Exception as e:
        print(f"Error cleaning up stuck videos: {e}")
    finally:
        db.close()


@app.get("/api/v1/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "attendance-tracking-api"}


@app.get("/api/v1/dashboard")
def get_dashboard_stats(video_id: str | None = None, db: Session = Depends(get_db)):
    """Get real-time dashboard statistics from the database."""
    today = date.today()

    if video_id:
        # Get employees only in this video
        total_employees = db.query(AttendanceRecord).filter(AttendanceRecord.video_id == video_id).count()
        today_records = db.query(AttendanceRecord).filter(
            AttendanceRecord.video_id == video_id,
            AttendanceRecord.status == "present"
        ).all()
    else:
        total_employees = db.query(Employee).filter(Employee.is_active == True).count()
        today_records = db.query(AttendanceRecord).filter(
            AttendanceRecord.attendance_date == today,
            AttendanceRecord.status == "present"
        ).all()

    present_today = len(today_records)
    absent_today = total_employees - present_today if total_employees > present_today else 0

    avg_minutes = 0
    late_arrivals = 0
    if today_records:
        total_mins = sum(r.total_minutes_present or 0 for r in today_records)
        avg_minutes = total_mins / len(today_records) if today_records else 0
        for r in today_records:
            if r.first_seen_at and r.first_seen_at.hour >= 9 and r.first_seen_at.minute > 15:
                late_arrivals += 1

    videos_processed = db.query(Video).filter(Video.status == "completed").count()

    # Department breakdown
    if video_id:
        departments = db.query(Employee.department, func.count(Employee.id)).join(AttendanceRecord).filter(
            Employee.is_active == True, Employee.department != None, AttendanceRecord.video_id == video_id
        ).group_by(Employee.department).all()
    else:
        departments = db.query(Employee.department, func.count(Employee.id)).filter(
            Employee.is_active == True, Employee.department != None
        ).group_by(Employee.department).all()

    dept_breakdown = []
    for dept_name, dept_count in departments:
        if video_id:
            dept_present = db.query(AttendanceRecord).join(Employee).filter(
                AttendanceRecord.video_id == video_id,
                AttendanceRecord.status == "present",
                Employee.department == dept_name,
            ).count()
        else:
            dept_present = db.query(AttendanceRecord).join(Employee).filter(
                AttendanceRecord.attendance_date == today,
                AttendanceRecord.status == "present",
                Employee.department == dept_name,
            ).count()
        dept_breakdown.append({
            "department": dept_name,
            "present": dept_present,
            "absent": dept_count - dept_present if dept_count > dept_present else 0,
        })

    # Recent activity from tracking logs
    logs_query = db.query(TrackingLog).join(Employee).filter(TrackingLog.employee_id != None)
    if video_id:
        logs_query = logs_query.filter(TrackingLog.video_id == video_id)
        
    recent_logs = logs_query.order_by(TrackingLog.frame_timestamp.desc()).limit(8).all()

    recent_activity = []
    for log in recent_logs:
        emp = log.employee
        event_type = "Zone Change"
        if log.zone and "entrance" in log.zone.lower():
            event_type = "Arrived"
        elif log.zone and "cafeteria" in log.zone.lower():
            event_type = "Break Started"

        recent_activity.append({
            "employee_name": emp.name if emp else "Unknown",
            "event": event_type,
            "time": log.frame_timestamp.strftime("%I:%M %p") if log.frame_timestamp else "",
            "zone": log.zone or "Unknown",
        })

    # Weekly trend (last 7 days)
    from datetime import timedelta
    weekly_trend = []
    if video_id:
        # If filtering by video, just show a single bar for this video's day
        video = db.query(Video).filter(Video.id == video_id).first()
        v_day = video.processed_at.date() if video and video.processed_at else today
        weekly_trend.append({
            "day": v_day.strftime("%a"),
            "present": present_today,
            "absent": absent_today,
        })
    else:
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            day_present = db.query(AttendanceRecord).filter(
                AttendanceRecord.attendance_date == day,
                AttendanceRecord.status == "present"
            ).count()
            weekly_trend.append({
                "day": day.strftime("%a"),
                "present": day_present,
                "absent": total_employees - day_present,
            })

    return {
        "total_employees": total_employees,
        "present_today": present_today,
        "absent_today": absent_today,
        "average_hours": round(avg_minutes / 60, 1) if avg_minutes else 0,
        "late_arrivals": late_arrivals,
        "videos_processed": videos_processed,
        "department_breakdown": dept_breakdown,
        "weekly_trend": weekly_trend,
        "recent_activity": recent_activity,
    }
