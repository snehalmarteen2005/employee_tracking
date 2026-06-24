"""Reports router — fully implemented."""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime, timedelta
import io
import csv

from app.database import get_db
from app.models.attendance import AttendanceRecord
from app.models.employee import Employee
from app.models.video import Video, VideoJob
from app.models.tracking_log import TrackingLog
from app.models.user import User

router = APIRouter()


@router.get("/daily")
def get_daily_report(date_filter: str | None = None, db: Session = Depends(get_db)):
    """Get daily attendance report."""
    today = date.today()
    if date_filter:
        try:
            today = datetime.strptime(date_filter, "%Y-%m-%d").date()
        except ValueError:
            pass

    total_employees = db.query(Employee).filter(Employee.is_active == True).count()

    records = db.query(AttendanceRecord).filter(
        AttendanceRecord.attendance_date == today
    ).all()

    present = len(records)
    absent = total_employees - present
    late_arrivals = 0
    early_departures = 0
    total_hours = 0

    report_records = []
    for rec in records:
        emp = rec.employee
        hours = round(float(rec.total_minutes_present or 0) / 60, 1)  # type: ignore
        total_hours += hours

        entry_str = rec.first_seen_at.strftime("%H:%M") if rec.first_seen_at else "—"
        exit_str = rec.last_seen_at.strftime("%H:%M") if rec.last_seen_at else "—"

        if rec.first_seen_at and rec.first_seen_at.hour >= 9 and rec.first_seen_at.minute > 15:
            late_arrivals += 1
        if rec.last_seen_at and rec.last_seen_at.hour < 17:
            early_departures += 1

        report_records.append({
            "employee_code": emp.employee_code if emp else "N/A",
            "name": emp.name if emp else "Unknown",
            "entry": entry_str,
            "exit": exit_str,
            "hours": hours,
            "status": rec.status or "present",
        })

    return {
        "date": str(today),
        "total_employees": total_employees,
        "present": present,
        "absent": absent,
        "average_hours": round(float(total_hours) / present, 1) if present > 0 else 0,  # type: ignore
        "late_arrivals": late_arrivals,
        "early_departures": early_departures,
        "records": report_records,
    }


@router.get("/weekly")
def get_weekly_report(week_start: str | None = None, db: Session = Depends(get_db)):
    """Get weekly attendance report."""
    today = date.today()
    if week_start:
        try:
            today = datetime.strptime(week_start, "%Y-%m-%d").date()
        except ValueError:
            pass

    # Go back to Monday of the current week
    start = today - timedelta(days=today.weekday())
    end = start + timedelta(days=6)

    total_employees = db.query(Employee).filter(Employee.is_active == True).count()

    # Get attendance for each day in the week
    daily_data = []
    total_present = 0
    total_hours = 0
    days_with_data = 0

    for i in range(7):
        day = start + timedelta(days=i)
        day_records = db.query(AttendanceRecord).filter(
            AttendanceRecord.attendance_date == day,
            AttendanceRecord.status == "present"
        ).all()

        present = len(day_records)
        absent = total_employees - present
        total_present += present

        day_hours = sum((r.total_minutes_present or 0) / 60 for r in day_records)
        if present > 0:
            total_hours += day_hours / present
            days_with_data += 1

        daily_data.append({
            "date": str(day),
            "day": day.strftime("%a"),
            "present": present,
            "absent": absent,
        })

    avg_rate = round(float(total_present) / (total_employees * max(days_with_data, 1)) * 100) if total_employees > 0 else 0  # type: ignore
    avg_hours = round(float(total_hours) / max(days_with_data, 1), 1)  # type: ignore

    return {
        "week_start": str(start),
        "week_end": str(end),
        "total_working_days": days_with_data,
        "average_attendance_rate": avg_rate,
        "average_hours_per_day": avg_hours,
        "daily_breakdown": daily_data,
    }


@router.get("/employee/{employee_id}")
def get_employee_report(employee_id: str, from_date: str | None = None, to_date: str | None = None, db: Session = Depends(get_db)):
    """Get attendance report for a specific employee."""
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        return {"employee_id": employee_id, "records": []}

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

    return {
        "employee_id": str(emp.id),
        "employee_name": emp.name,
        "employee_code": emp.employee_code,
        "total_records": len(records),
        "records": [
            {
                "date": str(r.attendance_date),
                "entry": r.first_seen_at.strftime("%H:%M") if r.first_seen_at else "—",
                "exit": r.last_seen_at.strftime("%H:%M") if r.last_seen_at else "—",
                "hours": round(float(r.total_minutes_present or 0) / 60, 1),  # type: ignore
                "status": r.status,
            }
            for r in records
        ],
    }


@router.get("/export")
def export_report(format: str = "csv", type: str = "daily", date_filter: str | None = None, db: Session = Depends(get_db)):
    """Export report as CSV."""
    today = date.today()
    if date_filter:
        try:
            today = datetime.strptime(date_filter, "%Y-%m-%d").date()
        except ValueError:
            pass

    records = db.query(AttendanceRecord).filter(
        AttendanceRecord.attendance_date == today
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Employee Code", "Name", "Date", "Entry Time", "Exit Time", "Hours", "Status"])

    for rec in records:
        emp = rec.employee
        writer.writerow([
            emp.employee_code if emp else "N/A",
            emp.name if emp else "Unknown",
            str(rec.attendance_date),
            rec.first_seen_at.strftime("%H:%M") if rec.first_seen_at else "",
            rec.last_seen_at.strftime("%H:%M") if rec.last_seen_at else "",
            round(float(rec.total_minutes_present or 0) / 60, 1),  # type: ignore
            rec.status,
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=attendance_{today}.csv"},
    )
