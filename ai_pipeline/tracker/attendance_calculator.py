"""
Attendance Calculator — Member 6 implements this.

Calculates entry/exit times, break durations, and working hours from tracking data.

TODO (Member 6):
    - Group track entries by employee
    - Detect gaps (breaks) in tracking data
    - Calculate first_seen, last_seen, total_minutes, break_minutes
"""

from ai_pipeline.interfaces import TrackEntry, AttendanceResult


class AttendanceCalculator:
    """Calculate attendance metrics from tracking data."""

    def __init__(self, break_threshold_minutes: int = 15):
        self.break_threshold_minutes = break_threshold_minutes

    def calculate(self, tracks: list[TrackEntry]) -> list[AttendanceResult]:
        """Calculate attendance for all employees from track data."""
        raise NotImplementedError("Member 6: Implement attendance calculation")

    def detect_breaks(self, employee_tracks: list[TrackEntry]) -> list[dict]:
        """
        Detect break periods from gaps in tracking data.

        A break is defined as a gap >= break_threshold_minutes
        where the employee is not detected.
        """
        raise NotImplementedError("Member 6: Implement break detection")
