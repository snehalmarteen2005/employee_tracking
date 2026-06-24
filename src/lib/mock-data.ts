import type { Employee } from "@/types/employee";
import type { AttendanceRecord, AttendanceDailySummary } from "@/types/attendance";
import type { DailyReport, DailyReportRecord, WeeklySummary } from "@/types/report";
import type { Video, VideoJob } from "@/types/video";
import type { DashboardStats } from "@/types/api";
import type { TrackingLog, EmployeeTimeline } from "@/types/tracking";

/* ─── EMPLOYEES (20) ─── */
export const mockEmployees: Employee[] = [
  { id: "e1", employee_code: "EMP001", name: "Alice Johnson", department: "Engineering", designation: "Senior Developer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 21, avg_hours: 8.2 } },
  { id: "e2", employee_code: "EMP002", name: "Bob Martinez", department: "Engineering", designation: "Backend Developer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 20, avg_hours: 7.8 } },
  { id: "e3", employee_code: "EMP003", name: "Clara Davis", department: "Design", designation: "UI/UX Designer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 22, avg_hours: 8.5 } },
  { id: "e4", employee_code: "EMP004", name: "David Kim", department: "Marketing", designation: "Marketing Manager", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 18, avg_hours: 7.2 } },
  { id: "e5", employee_code: "EMP005", name: "Emma Wilson", department: "Human Resources", designation: "HR Lead", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 21, avg_hours: 8.0 } },
  { id: "e6", employee_code: "EMP006", name: "Frank Thompson", department: "Finance", designation: "Financial Analyst", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 19, avg_hours: 7.5 } },
  { id: "e7", employee_code: "EMP007", name: "Grace Lee", department: "Engineering", designation: "Frontend Developer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 22, avg_hours: 8.8 } },
  { id: "e8", employee_code: "EMP008", name: "Henry Nguyen", department: "Operations", designation: "Ops Manager", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 17, avg_hours: 6.9 } },
  { id: "e9", employee_code: "EMP009", name: "Isabella Garcia", department: "Sales", designation: "Sales Executive", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 20, avg_hours: 7.6 } },
  { id: "e10", employee_code: "EMP010", name: "James Brown", department: "Product", designation: "Product Manager", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 21, avg_hours: 8.1 } },
  { id: "e11", employee_code: "EMP011", name: "Karen White", department: "Engineering", designation: "DevOps Engineer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 22, avg_hours: 9.0 } },
  { id: "e12", employee_code: "EMP012", name: "Leo Singh", department: "Design", designation: "Graphic Designer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 16, avg_hours: 6.5 } },
  { id: "e13", employee_code: "EMP013", name: "Maya Patel", department: "Finance", designation: "Accountant", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 20, avg_hours: 7.7 } },
  { id: "e14", employee_code: "EMP014", name: "Nathan Scott", department: "Marketing", designation: "Content Writer", profile_image_path: null, is_active: false, attendance_summary: { total_days: 22, present_days: 10, avg_hours: 5.2 } },
  { id: "e15", employee_code: "EMP015", name: "Olivia Chen", department: "Engineering", designation: "QA Engineer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 21, avg_hours: 8.3 } },
  { id: "e16", employee_code: "EMP016", name: "Peter Wang", department: "Sales", designation: "Sales Manager", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 19, avg_hours: 7.4 } },
  { id: "e17", employee_code: "EMP017", name: "Quinn Adams", department: "Human Resources", designation: "Recruiter", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 20, avg_hours: 7.9 } },
  { id: "e18", employee_code: "EMP018", name: "Rachel Green", department: "Operations", designation: "Logistics Lead", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 18, avg_hours: 7.1 } },
  { id: "e19", employee_code: "EMP019", name: "Sam Turner", department: "Product", designation: "Business Analyst", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 21, avg_hours: 8.0 } },
  { id: "e20", employee_code: "EMP020", name: "Tina Roberts", department: "Engineering", designation: "ML Engineer", profile_image_path: null, is_active: true, attendance_summary: { total_days: 22, present_days: 22, avg_hours: 8.6 } },
];

/* ─── ATTENDANCE RECORDS (30) ─── */
export const mockAttendance: AttendanceRecord[] = Array.from({ length: 30 }, (_, i) => {
  const emp = mockEmployees[i % 20];
  const day = String((i % 28) + 1).padStart(2, "0");
  const isPresent = Math.random() > 0.15;
  const entryH = 8 + Math.floor(Math.random() * 2);
  const entryM = Math.floor(Math.random() * 45);
  const exitH = 16 + Math.floor(Math.random() * 3);
  const exitM = Math.floor(Math.random() * 59);
  return {
    id: `att-${i + 1}`,
    employee_id: emp.id,
    employee_name: emp.name,
    employee_code: emp.employee_code,
    attendance_date: `2026-06-${day}`,
    first_seen_at: isPresent ? `${String(entryH).padStart(2, "0")}:${String(entryM).padStart(2, "0")}:00` : null,
    last_seen_at: isPresent ? `${String(exitH).padStart(2, "0")}:${String(exitM).padStart(2, "0")}:00` : null,
    total_minutes_present: isPresent ? (exitH - entryH) * 60 + (exitM - entryM) : 0,
    break_duration_minutes: isPresent ? 30 + Math.floor(Math.random() * 30) : 0,
    status: isPresent ? "present" : "absent",
    timeline: isPresent
      ? [
          { time: `${String(entryH).padStart(2, "0")}:${String(entryM).padStart(2, "0")}`, event: "entry" as const, zone: "Main Entrance", confidence: 0.97 },
          { time: `${String(entryH + 1).padStart(2, "0")}:00`, event: "zone_change" as const, zone: "Engineering Floor", confidence: 0.92 },
          { time: "12:30", event: "zone_change" as const, zone: "Cafeteria", confidence: 0.95 },
          { time: "13:15", event: "zone_change" as const, zone: "Engineering Floor", confidence: 0.91 },
          { time: `${String(exitH).padStart(2, "0")}:${String(exitM).padStart(2, "0")}`, event: "exit" as const, zone: "Main Entrance", confidence: 0.96 },
        ]
      : [],
  };
});

/* ─── DAILY SUMMARIES ─── */
export const mockDailySummaries: AttendanceDailySummary[] = Array.from({ length: 14 }, (_, i) => {
  const day = String(i + 1).padStart(2, "0");
  const present = 14 + Math.floor(Math.random() * 6);
  return {
    date: `2026-06-${day}`,
    total_employees: 20,
    present,
    absent: 20 - present,
    average_hours_worked: 7 + Math.round(Math.random() * 20) / 10,
    late_arrivals: Math.floor(Math.random() * 5),
    early_departures: Math.floor(Math.random() * 3),
  };
});

/* ─── DAILY REPORTS (10) ─── */
export const mockDailyReports: DailyReport[] = Array.from({ length: 10 }, (_, i) => {
  const day = String(i + 1).padStart(2, "0");
  const present = 14 + Math.floor(Math.random() * 6);
  const records: DailyReportRecord[] = mockEmployees.slice(0, present).map((emp) => ({
    employee_code: emp.employee_code,
    name: emp.name,
    entry: `0${8 + Math.floor(Math.random() * 2)}:${String(Math.floor(Math.random() * 59)).padStart(2, "0")}`,
    exit: `${16 + Math.floor(Math.random() * 3)}:${String(Math.floor(Math.random() * 59)).padStart(2, "0")}`,
    hours: 7 + Math.round(Math.random() * 20) / 10,
    status: "present" as const,
  }));
  return {
    date: `2026-06-${day}`,
    total_employees: 20,
    present,
    absent: 20 - present,
    average_hours: 7.6,
    late_arrivals: Math.floor(Math.random() * 5),
    early_departures: Math.floor(Math.random() * 3),
    records,
  };
});

/* ─── WEEKLY SUMMARIES ─── */
export const mockWeeklySummaries: WeeklySummary[] = [
  { week_start: "2026-06-01", total_working_days: 5, average_attendance_rate: 89, average_hours_per_day: 7.8, most_punctual: "Clara Davis", most_absent: "Nathan Scott" },
  { week_start: "2026-06-08", total_working_days: 5, average_attendance_rate: 92, average_hours_per_day: 8.1, most_punctual: "Karen White", most_absent: "Leo Singh" },
];

/* ─── VIDEOS (5) ─── */
export const mockVideos: Video[] = [
  { id: "v1", filename: "office_cam_lobby_2026-06-16.mp4", file_path: "/storage/videos/v1.mp4", status: "completed", duration_seconds: 28800, frame_count: 14400, uploaded_at: "2026-06-16T08:00:00Z", processed_at: "2026-06-16T09:15:00Z" },
  { id: "v2", filename: "office_cam_floor2_2026-06-15.mp4", file_path: "/storage/videos/v2.mp4", status: "completed", duration_seconds: 25200, frame_count: 12600, uploaded_at: "2026-06-15T08:30:00Z", processed_at: "2026-06-15T10:00:00Z" },
  { id: "v3", filename: "office_cam_cafeteria_2026-06-16.mp4", file_path: "/storage/videos/v3.mp4", status: "processing", duration_seconds: 14400, frame_count: null, uploaded_at: "2026-06-16T11:00:00Z", processed_at: null },
  { id: "v4", filename: "office_cam_entrance_2026-06-14.mp4", file_path: "/storage/videos/v4.mp4", status: "failed", duration_seconds: 32400, frame_count: null, uploaded_at: "2026-06-14T07:45:00Z", processed_at: null },
  { id: "v5", filename: "office_cam_parking_2026-06-16.mp4", file_path: "/storage/videos/v5.mp4", status: "uploaded", duration_seconds: null, frame_count: null, uploaded_at: "2026-06-16T12:30:00Z", processed_at: null },
];

export const mockVideoJobs: VideoJob[] = [
  { id: "j1", video_id: "v3", stage: "detection", status: "running", progress: { percentage: 62, current_frame: 4464 }, error_message: null },
  { id: "j2", video_id: "v4", stage: "recognition", status: "failed", progress: { percentage: 34 }, error_message: "Model checkpoint corrupted" },
];

/* ─── DASHBOARD STATS ─── */
export const mockDashboardStats: DashboardStats = {
  total_employees: 20,
  present_today: 17,
  absent_today: 3,
  average_hours: 7.8,
  late_arrivals: 3,
  videos_processed: 12,
  department_breakdown: [
    { department: "Engineering", present: 5, absent: 1 },
    { department: "Design", present: 1, absent: 1 },
    { department: "Marketing", present: 1, absent: 1 },
    { department: "HR", present: 2, absent: 0 },
    { department: "Finance", present: 2, absent: 0 },
    { department: "Operations", present: 2, absent: 0 },
    { department: "Sales", present: 2, absent: 0 },
    { department: "Product", present: 2, absent: 0 },
  ],
  weekly_trend: [
    { day: "Mon", present: 18, absent: 2 },
    { day: "Tue", present: 17, absent: 3 },
    { day: "Wed", present: 19, absent: 1 },
    { day: "Thu", present: 16, absent: 4 },
    { day: "Fri", present: 17, absent: 3 },
    { day: "Sat", present: 5, absent: 15 },
    { day: "Sun", present: 0, absent: 20 },
  ],
  recent_activity: [
    { employee_name: "Alice Johnson", event: "Arrived", time: "09:02 AM", zone: "Main Entrance" },
    { employee_name: "Bob Martinez", event: "Arrived", time: "09:15 AM", zone: "Main Entrance" },
    { employee_name: "Clara Davis", event: "Zone Change", time: "10:30 AM", zone: "Design Studio" },
    { employee_name: "David Kim", event: "Break Started", time: "12:00 PM", zone: "Cafeteria" },
    { employee_name: "Emma Wilson", event: "Arrived", time: "08:45 AM", zone: "Main Entrance" },
    { employee_name: "Frank Thompson", event: "Left", time: "05:30 PM", zone: "Main Entrance" },
    { employee_name: "Grace Lee", event: "Zone Change", time: "02:15 PM", zone: "Meeting Room B" },
    { employee_name: "Henry Nguyen", event: "Late Arrival", time: "10:20 AM", zone: "Main Entrance" },
  ],
};

/* ─── EMPLOYEE TIMELINES ─── */
export const mockTimelines: EmployeeTimeline[] = mockEmployees.slice(0, 5).map((emp) => ({
  employee_id: emp.id,
  employee_name: emp.name,
  date: "2026-06-16",
  entries: [
    { time: "09:02", event: "entry" as const, zone: "Main Entrance", confidence: 0.97 },
    { time: "09:10", event: "zone_change" as const, zone: "Elevator B", confidence: 0.91 },
    { time: "09:15", event: "zone_change" as const, zone: "Engineering Floor", confidence: 0.94 },
    { time: "12:30", event: "break_start" as const, zone: "Cafeteria", confidence: 0.96 },
    { time: "13:15", event: "break_end" as const, zone: "Engineering Floor", confidence: 0.93 },
    { time: "15:00", event: "zone_change" as const, zone: "Meeting Room A", confidence: 0.89 },
    { time: "16:00", event: "zone_change" as const, zone: "Engineering Floor", confidence: 0.92 },
    { time: "17:30", event: "exit" as const, zone: "Main Entrance", confidence: 0.98 },
  ],
}));
