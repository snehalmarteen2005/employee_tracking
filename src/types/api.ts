/**
 * Shared API types — used by api-client and all hooks.
 */

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pages: number;
}

export interface ApiError {
  detail: string;
  status_code: number;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    full_name: string;
    role: "admin" | "viewer";
  };
}

export interface DashboardStats {
  total_employees: number;
  present_today: number;
  absent_today: number;
  average_hours: number;
  late_arrivals: number;
  videos_processed: number;
  department_breakdown: { department: string; present: number; absent: number }[];
  weekly_trend: { day: string; present: number; absent: number }[];
  recent_activity: { employee_name: string; event: string; time: string; zone: string }[];
}
