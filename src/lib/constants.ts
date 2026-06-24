export const APP_NAME = "AttendIQ";
export const APP_DESCRIPTION = "AI-Based Employee Tracking & Attendance Analytics";

export const NAV_ITEMS = [
  { label: "Dashboard", href: "/dashboard", icon: "LayoutDashboard" },
  { label: "Employees", href: "/employees", icon: "Users" },
  { label: "Reports", href: "/reports", icon: "BarChart3" },
  { label: "Upload Video", href: "/upload", icon: "Upload" },
  { label: "Settings", href: "/settings", icon: "Settings" },
] as const;

export const DEPARTMENTS = [
  "Engineering",
  "Design",
  "Marketing",
  "Human Resources",
  "Finance",
  "Operations",
  "Sales",
  "Product",
] as const;

export const VIDEO_STAGES = [
  "frames",
  "detection",
  "recognition",
  "tracking",
  "attendance",
] as const;
