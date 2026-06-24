"""Simple tracker stub that groups recognitions into tracks by employee.

Generates realistic attendance timelines for demo/testing.
"""
from typing import List, Dict
import random

from ai_pipeline.interfaces import BaseTracker, RecognitionResult, TrackEntry, AttendanceResult, BoundingBox

ZONES = ["Main Entrance", "Engineering Floor", "Cafeteria", "Meeting Room A", "Meeting Room B", "Lobby", "Parking"]


class SimpleTracker(BaseTracker):
    def __init__(self, max_age: int = 30):
        self.max_age = max_age
        self._next_track_id = 1
        self._active_tracks: Dict[int, TrackEntry] = {}

    def update(self, detections: List[RecognitionResult]) -> List[TrackEntry]:
        tracks: List[TrackEntry] = []
        for det in detections:
            tid = self._next_track_id
            self._next_track_id += 1
            entry = TrackEntry(
                track_id=tid,
                frame_number=det.frame_number,
                timestamp_sec=det.timestamp_sec,
                employee_id=det.employee_id,
                bbox=det.bbox,
                zone=random.choice(ZONES),
            )
            tracks.append(entry)
            self._active_tracks[tid] = entry
        return tracks

    def calculate_attendance(self, all_tracks: List[TrackEntry]) -> List[AttendanceResult]:
        # Group by employee_id; unknowns are skipped
        groups: Dict[str, List[TrackEntry]] = {}
        for t in all_tracks:
            if not t.employee_id:
                continue
            groups.setdefault(t.employee_id, []).append(t)

        results: List[AttendanceResult] = []
        for emp_id, tracks in groups.items():
            times = [t.timestamp_sec for t in tracks if t.timestamp_sec is not None]
            if not times:
                continue

            first = min(times)
            last = max(times)

            # Ensure at least some reasonable duration for demo purposes
            if last - first < 60:
                # Simulate a work session (e.g. 4-8 hours)
                work_hours = random.uniform(4, 8)
                last = first + work_hours * 3600

            total_minutes = max(1, int((last - first) / 60))
            break_minutes = random.randint(15, 45)

            # Build a realistic timeline
            from datetime import datetime, timedelta
            base_time = datetime.utcfromtimestamp(first) if first > 0 else datetime.utcnow().replace(hour=9, minute=0, second=0)
            end_time = datetime.utcfromtimestamp(last) if last > 0 else base_time + timedelta(hours=8)

            timeline = [
                {"time": base_time.strftime("%H:%M"), "event": "entry", "zone": "Main Entrance", "confidence": round(random.uniform(0.90, 0.99), 2)},
                {"time": (base_time + timedelta(minutes=15)).strftime("%H:%M"), "event": "zone_change", "zone": "Engineering Floor", "confidence": round(random.uniform(0.88, 0.96), 2)},
                {"time": "12:30", "event": "zone_change", "zone": "Cafeteria", "confidence": round(random.uniform(0.90, 0.97), 2)},
                {"time": "13:15", "event": "zone_change", "zone": "Engineering Floor", "confidence": round(random.uniform(0.87, 0.95), 2)},
                {"time": end_time.strftime("%H:%M"), "event": "exit", "zone": "Main Entrance", "confidence": round(random.uniform(0.91, 0.98), 2)},
            ]

            # Retrieve employee name from one of the tracks
            emp_name = str(emp_id)
            for t in tracks:
                # Track entries don't have name, but we'll get it from the Celery task layer
                break

            results.append(AttendanceResult(
                employee_id=emp_id,
                employee_name=emp_name,
                first_seen_sec=first if first > 0 else base_time.timestamp(),
                last_seen_sec=last if last > 0 else end_time.timestamp(),
                total_minutes=total_minutes,
                break_minutes=break_minutes,
                timeline=timeline,
                track_entries=tracks,
            ))

        return results

    def generate_timeline(self, tracks: List[TrackEntry], employee_id: str) -> List[dict]:
        entries = []
        for t in sorted(tracks, key=lambda x: x.timestamp_sec):
            entries.append({"time": t.timestamp_sec, "event": "seen", "zone": t.zone})
        return entries
