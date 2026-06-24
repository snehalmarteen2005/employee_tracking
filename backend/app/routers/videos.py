"""Video management router — fully implemented."""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import shutil
import os
import uuid
from app.models.video import Video, VideoJob
from app.models.user import User
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog

from app.database import get_db
from app.celery_app import process_video_task
from app.dependencies import get_current_user

router = APIRouter()


from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks

@router.post("/upload")
def upload_video(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Upload a video file for processing."""
    try:
        os.makedirs("../storage/videos", exist_ok=True)

        original_filename = file.filename or "uploaded_video.mp4"
        file_extension = os.path.splitext(original_filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("../storage/videos", unique_filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        video = Video(
            uploaded_by=current_user.id,
            filename=original_filename,
            file_path=file_path,
            status="uploaded"
        )
        db.add(video)
        db.commit()
        db.refresh(video)

        # Run process_video_task in the background using FastAPI BackgroundTasks
        background_tasks.add_task(process_video_task, str(video.id))

        return {
            "message": "Video uploaded and processing started",
            "video_id": str(video.id),
            "task_id": "fastapi-background-task"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
def list_videos(page: int = 1, status: str | None = None, db: Session = Depends(get_db)):
    """List all uploaded videos."""
    query = db.query(Video)
    if status:
        query = query.filter(Video.status == status)

    total = query.count()
    limit = 20
    offset = (page - 1) * limit
    items = query.order_by(Video.uploaded_at.desc()).offset(offset).limit(limit).all()

    result = []
    for v in items:
        # Get latest job status
        job = db.query(VideoJob).filter(VideoJob.video_id == v.id).order_by(VideoJob.started_at.desc()).first()
        
        # Count detected people from attendance records
        attendance_count = db.query(AttendanceRecord).filter(AttendanceRecord.video_id == v.id).count()
        
        result.append({
            "id": str(v.id),
            "filename": v.filename,
            "file_path": v.file_path,
            "status": v.status,
            "duration_seconds": v.duration_seconds,
            "frame_count": v.frame_count,
            "uploaded_at": v.uploaded_at.isoformat() + "Z" if v.uploaded_at else None,
            "processed_at": v.processed_at.isoformat() + "Z" if v.processed_at else None,
            "video_metadata": v.video_metadata or {},
            "persons_detected": attendance_count,
            "current_stage": job.stage if job else None,
            "progress": job.progress if job else None,
        })

    return {"items": result, "total": total, "page": page, "pages": (total // limit) + 1}


@router.get("/{video_id}")
def get_video(video_id: str, db: Session = Depends(get_db)):
    """Get video details including processing jobs and attendance results."""
    # Schema updated
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")

        # Get all jobs
        jobs = db.query(VideoJob).filter(VideoJob.video_id == video_id).all()
        
        # Get attendance records from this video
        attendance_records = db.query(AttendanceRecord).filter(AttendanceRecord.video_id == video_id).all()
        
        attendance_data = []
        for rec in attendance_records:
            emp = rec.employee
            # Get face image URL from employee profile or face embeddings
            face_image_url = None
            if emp:
                if emp.profile_image_path:
                    face_image_url = emp.profile_image_path
                elif emp.face_embeddings:
                    for fe in emp.face_embeddings:
                        if fe.face_image_path:
                            face_image_url = fe.face_image_path
                            break
            
            is_unknown = emp and emp.name and emp.name.startswith("Unknown Person")
            
            attendance_data.append({
                "id": str(rec.id),
                "employee_id": str(rec.employee_id),
                "employee_name": emp.name if emp else "Unknown",
                "employee_code": emp.employee_code if emp else "N/A",
                "department": emp.department if emp else "",
                "first_seen_at": rec.first_seen_at.strftime("%H:%M:%S") if rec.first_seen_at else None,
                "last_seen_at": rec.last_seen_at.strftime("%H:%M:%S") if rec.last_seen_at else None,
                "total_minutes_present": rec.total_minutes_present or 0,
                "status": rec.status,
                "confidence": rec.timeline[0].get("confidence", 0) if rec.timeline and isinstance(rec.timeline, list) and len(rec.timeline) > 0 and isinstance(rec.timeline[0], dict) else 0,
                "timeline": rec.timeline or [],
                "face_image_url": face_image_url,
                "is_unknown": is_unknown,
            })

        # Get tracking stats
        tracking_count = db.query(TrackingLog).filter(TrackingLog.video_id == video_id).count()
        
        # Heatmap data
        from sqlalchemy import func as sqlfunc
        zone_data = db.query(
            TrackingLog.zone, sqlfunc.count(TrackingLog.id)
        ).filter(
            TrackingLog.video_id == video_id
        ).group_by(TrackingLog.zone).all()

        return {
            "id": str(video.id),
            "filename": video.filename,
            "file_path": video.file_path,
            "status": video.status,
            "duration_seconds": video.duration_seconds,
            "frame_count": video.frame_count,
            "uploaded_at": video.uploaded_at.isoformat() + "Z" if video.uploaded_at else None,
            "processed_at": video.processed_at.isoformat() + "Z" if video.processed_at else None,
            "video_metadata": video.video_metadata or {},
            "jobs": [
                {
                    "id": str(j.id),
                    "stage": j.stage,
                    "status": j.status,
                    "progress": j.progress,
                    "error_message": j.error_message,
                    "started_at": j.started_at.isoformat() + "Z" if j.started_at else None,
                    "completed_at": j.completed_at.isoformat() + "Z" if j.completed_at else None,
                }
                for j in jobs
            ],
            "attendance": attendance_data,
            "tracking_events": tracking_count,
            "zone_heatmap": [{"zone": z[0] or "Unknown", "count": z[1]} for z in zone_data],
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{video_id}/process")
def start_processing(video_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Start the AI pipeline processing for a video."""
    background_tasks.add_task(process_video_task, video_id)
    return {"message": "Processing started", "task_id": "fastapi-background-task"}


@router.post("/{video_id}/cancel")
def cancel_processing(video_id: str, db: Session = Depends(get_db)):
    """Cancel the AI pipeline processing for a video."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    job = db.query(VideoJob).filter(VideoJob.video_id == video_id).order_by(VideoJob.started_at.desc()).first()
    
    # If the video is stuck but has no job, or the job is stuck
    if video.status in ("uploaded", "processing"):
        video.status = "failed" # type: ignore
        if job and str(job.status) in ("running", "pending"):
            job.status = "cancelled" # type: ignore
            job.error_message = "Cancelled by user" # type: ignore
        db.commit()
        return {"message": "Processing cancelled"}

    raise HTTPException(status_code=400, detail="Video is not in a cancellable state")


@router.get("/{video_id}/status")
def get_processing_status(video_id: str, db: Session = Depends(get_db)):
    """Get current processing status and progress."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    job = db.query(VideoJob).filter(VideoJob.video_id == video_id).order_by(VideoJob.started_at.desc()).first()

    return {
        "video_id": str(video.id),
        "video_status": video.status,
        "current_stage": job.stage if job else None,
        "job_status": job.status if job else None,
        "progress": job.progress if job else {"percentage": 0},
        "error_message": job.error_message if job else None,
    }


@router.put("/employees/{employee_id}/identify")
def identify_employee(employee_id: str, body: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update an unknown employee's name, code, and department.
    
    This endpoint is used from the video detail modal when the user
    wants to assign a real identity to a detected unknown face.
    """
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    if "name" in body and body["name"]:
        employee.name = body["name"]
    if "employee_code" in body and body["employee_code"]:
        # Check for duplicate codes
        existing = db.query(Employee).filter(
            Employee.employee_code == body["employee_code"],
            Employee.id != employee_id,
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Employee code already in use")
        employee.employee_code = body["employee_code"]
    if "department" in body and body["department"]:
        employee.department = body["department"]
    if "designation" in body:
        employee.designation = body["designation"]
    
    db.commit()
    db.refresh(employee)
    
    return {
        "success": True,
        "employee": {
            "id": str(employee.id),
            "name": employee.name,
            "employee_code": employee.employee_code,
            "department": employee.department,
            "profile_image_path": employee.profile_image_path,
        }
    }
