"""Attendance router — fully implemented."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime

from app.database import get_db
from app.models.attendance import AttendanceRecord
from app.models.employee import Employee
from app.models.tracking_log import TrackingLog
from app.models.video import Video, VideoJob
from app.models.user import User
import math

router = APIRouter()


@router.get("/")
def list_attendance(date_filter: str | None = None, employee_id: str | None = None, page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    """List attendance records with filters."""
    query = db.query(AttendanceRecord).join(Employee, AttendanceRecord.employee_id == Employee.id)

    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
            query = query.filter(AttendanceRecord.attendance_date == filter_date)
        except ValueError:
            pass

    if employee_id:
        query = query.filter(AttendanceRecord.employee_id == employee_id)

    total = query.count()
    pages = math.ceil(total / limit) if total > 0 else 0
    offset = (page - 1) * limit

    records = query.order_by(AttendanceRecord.attendance_date.desc(), AttendanceRecord.first_seen_at.desc()).offset(offset).limit(limit).all()

    items = []
    for rec in records:
        emp = rec.employee
        items.append({
            "id": str(rec.id),
            "employee_id": str(rec.employee_id),
            "employee_name": emp.name if emp else "Unknown",
            "employee_code": emp.employee_code if emp else "N/A",
            "attendance_date": str(rec.attendance_date),
            "first_seen_at": rec.first_seen_at.strftime("%H:%M:%S") if rec.first_seen_at else None,
            "last_seen_at": rec.last_seen_at.strftime("%H:%M:%S") if rec.last_seen_at else None,
            "total_minutes_present": rec.total_minutes_present or 0,
            "break_duration_minutes": rec.break_duration_minutes or 0,
            "status": rec.status or "absent",
            "timeline": rec.timeline or [],
        })

    return {"items": items, "total": total, "page": page, "pages": pages}


@router.get("/summary")
def get_daily_summary(date_filter: str | None = None, db: Session = Depends(get_db)):
    """Get attendance summary for a date."""
    today = date.today()
    if date_filter:
        try:
            today = datetime.strptime(date_filter, "%Y-%m-%d").date()
        except ValueError:
            pass

    total_employees = db.query(Employee).filter(Employee.is_active == True).count()
    
    present_records = db.query(AttendanceRecord).filter(
        AttendanceRecord.attendance_date == today,
        AttendanceRecord.status == "present"
    ).all()

    present = len(present_records)
    absent = total_employees - present

    avg_minutes = 0
    late_arrivals = 0
    if present_records:
        total_mins = sum(r.total_minutes_present or 0 for r in present_records)
        avg_minutes = total_mins / len(present_records)
        for r in present_records:
            if r.first_seen_at and r.first_seen_at.hour >= 9 and r.first_seen_at.minute > 15:
                late_arrivals += 1

    return {
        "date": str(today),
        "total_employees": total_employees,
        "present": present,
        "absent": absent,
        "average_hours_worked": round(float(avg_minutes) / 60, 1),  # type: ignore
        "late_arrivals": late_arrivals,
    }


@router.get("/employee/{employee_id}")
def get_employee_attendance(employee_id: str, from_date: str | None = None, to_date: str | None = None, db: Session = Depends(get_db)):
    """Get attendance history for a specific employee."""
    query = db.query(AttendanceRecord).filter(AttendanceRecord.employee_id == employee_id)

    if from_date:
        try:
            query = query.filter(AttendanceRecord.attendance_date >= datetime.strptime(from_date, "%Y-%m-%d").date())
        except ValueError:
            pass
    if to_date:
        try:
            query = query.filter(AttendanceRecord.attendance_date <= datetime.strptime(to_date, "%Y-%m-%d").date())
        except ValueError:
            pass

    records = query.order_by(AttendanceRecord.attendance_date.desc()).all()

    return [
        {
            "id": str(r.id),
            "attendance_date": str(r.attendance_date),
            "first_seen_at": r.first_seen_at.strftime("%H:%M:%S") if r.first_seen_at else None,
            "last_seen_at": r.last_seen_at.strftime("%H:%M:%S") if r.last_seen_at else None,
            "total_minutes_present": r.total_minutes_present or 0,
            "break_duration_minutes": r.break_duration_minutes or 0,
            "status": r.status,
            "timeline": r.timeline or [],
        }
        for r in records
    ]
