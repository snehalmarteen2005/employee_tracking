/**
 * Attendance types — shared across all frontend components.
 */

export interface TimelineEntry {
  time: string;
  event: "entry" | "exit" | "zone_change";
  zone: string;
  confidence?: number;
}

export interface AttendanceRecord {
  id: string;
  employee_id: string;
  employee_name: string;
  employee_code: string;
  attendance_date: string;
  first_seen_at: string | null;
  last_seen_at: string | null;
  total_minutes_present: number;
  break_duration_minutes: number;
  status: "present" | "absent" | "partial";
  timeline: TimelineEntry[];
}

export interface AttendanceDailySummary {
  date: string;
  total_employees: number;
  present: number;
  absent: number;
  average_hours_worked: number;
  late_arrivals: number;
  early_departures: number;
}
