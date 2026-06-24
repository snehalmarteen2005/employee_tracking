/**
 * User types — admin/viewer accounts.
 */

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "viewer";
  avatar_url?: string;
  is_active: boolean;
  created_at: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface UserSettings {
  theme: "light" | "dark" | "system";
  notifications_enabled: boolean;
  email_reports: boolean;
}
