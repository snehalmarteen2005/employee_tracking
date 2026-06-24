/**
 * Video types — shared across all frontend components.
 */

export interface Video {
  id: string;
  filename: string;
  file_path: string;
  status: "uploaded" | "processing" | "completed" | "failed";
  duration_seconds: number | null;
  frame_count: number | null;
  uploaded_at: string;
  processed_at: string | null;
}

export interface VideoJob {
  id: string;
  video_id: string;
  stage: "frames" | "detection" | "recognition" | "tracking" | "attendance";
  status: "pending" | "running" | "completed" | "failed";
  progress: { percentage: number; current_frame?: number };
  error_message: string | null;
}

export interface ProcessingStatus {
  video_id: string;
  overall_status: string;
  stages: {
    stage: string;
    status: string;
    progress: number;
  }[];
}
