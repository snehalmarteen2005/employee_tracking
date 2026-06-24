/**
 * Report types — shared across all frontend components.
 */

export interface DailyReportRecord {
  employee_code: string;
  name: string;
  entry: string;
  exit: string;
  hours: number;
  status: "present" | "absent" | "partial";
}

export interface DailyReport {
  date: string;
  total_employees: number;
  present: number;
  absent: number;
  average_hours: number;
  late_arrivals: number;
  early_departures: number;
  records: DailyReportRecord[];
}

export interface WeeklySummary {
  week_start: string;
  total_working_days: number;
  average_attendance_rate: number;
  average_hours_per_day: number;
  most_punctual: string;
  most_absent: string;
}
