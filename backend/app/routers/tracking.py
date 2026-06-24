"""Tracking router — fully implemented."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.tracking_log import TrackingLog
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.video import Video, VideoJob
from app.models.user import User

router = APIRouter()


@router.get("/logs/{video_id}")
def get_tracking_logs(video_id: str, employee_id: str | None = None, frame_start: int | None = None, frame_end: int | None = None, db: Session = Depends(get_db)):
    """Get tracking logs for a video."""
    query = db.query(TrackingLog).filter(TrackingLog.video_id == video_id)

    if employee_id:
        query = query.filter(TrackingLog.employee_id == employee_id)
    if frame_start is not None:
        query = query.filter(TrackingLog.frame_number >= frame_start)
    if frame_end is not None:
        query = query.filter(TrackingLog.frame_number <= frame_end)

    logs = query.order_by(TrackingLog.frame_number.asc()).all()

    return [
        {
            "id": str(log.id),
            "video_id": str(log.video_id),
            "employee_id": str(log.employee_id) if log.employee_id else None,
            "track_id": log.track_id,
            "frame_number": log.frame_number,
            "frame_timestamp": log.frame_timestamp.isoformat() if log.frame_timestamp else None,
            "bounding_box": log.bounding_box,
            "zone": log.zone,
            "confidence": log.confidence,
        }
        for log in logs
    ]


@router.get("/heatmap/{video_id}")
def get_heatmap_data(video_id: str, db: Session = Depends(get_db)):
    """Get zone heatmap data for a video."""
    logs = db.query(TrackingLog).filter(TrackingLog.video_id == video_id).all()

    zone_counts = {}
    for log in logs:
        zone = log.zone or "Unknown"
        if zone not in zone_counts:
            zone_counts[zone] = {"zone": zone, "count": 0, "unique_employees": set()}
        zone_counts[zone]["count"] += 1
        if log.employee_id:
            zone_counts[zone]["unique_employees"].add(str(log.employee_id))

    zones = []
    for zone_name, data in zone_counts.items():
        zones.append({
            "zone": data["zone"],
            "total_detections": data["count"],
            "unique_employees": len(data["unique_employees"]),
        })

    return {"zones": zones}
