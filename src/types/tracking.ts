/**
 * Tracking types — represents DeepSORT movement data.
 */

export interface TrackingLog {
  id: string;
  video_id: string;
  employee_id: string;
  employee_name: string;
  timestamp: string;
  zone: string;
  bounding_box: [number, number, number, number];
  confidence: number;
}

export interface EmployeeTimeline {
  employee_id: string;
  employee_name: string;
  date: string;
  entries: TimelineEvent[];
}

export interface TimelineEvent {
  time: string;
  event: "entry" | "exit" | "zone_change" | "break_start" | "break_end";
  zone: string;
  confidence: number;
}
