import { api } from "./api";
import { Video, VideoJob } from "@/types";

export const VideoService = {
  async getVideos(): Promise<Video[]> {
    const response = await api.get("/videos/");
    return response.data.items;
  },

  async getVideoDetails(id: string): Promise<any> {
    const response = await api.get(`/videos/${id}`);
    return response.data;
  },

  async getActiveJobs(): Promise<VideoJob[]> {
    const response = await api.get("/videos/", { params: { status: "processing" } });
    const videos = response.data.items || [];
    return videos
      .filter((v: any) => v.current_stage && v.progress)
      .map((v: any) => ({
        id: v.id,
        video_id: v.id,
        stage: v.current_stage,
        status: v.status === "processing" ? "running" : v.status,
        progress: v.progress || { percentage: 0 },
        error_message: null,
      }));
  },

  async uploadVideo(file: File): Promise<{ id: string }> {
    const formData = new FormData();
    formData.append("file", file);
    const response = await api.post("/videos/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  },

  async getVideoStatus(id: string): Promise<any> {
    const response = await api.get(`/videos/${id}/status`);
    return response.data;
  },
};
