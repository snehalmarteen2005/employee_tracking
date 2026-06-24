/**
 * Employee types — shared across all frontend components.
 */

export interface Employee {
  id: string;
  employee_code: string;
  name: string;
  department: string;
  designation: string;
  profile_image_path: string | null;
  is_active: boolean;
  attendance_summary?: AttendanceSummary;
}

export interface AttendanceSummary {
  total_days: number;
  present_days: number;
  avg_hours: number;
}

export interface EmployeeCreate {
  employee_code: string;
  name: string;
  department: string;
  designation: string;
}

export interface EmployeeUpdate {
  name?: string;
  department?: string;
  designation?: string;
  is_active?: boolean;
}
