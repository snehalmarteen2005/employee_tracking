import { api } from "./api";
import { DailyReport, WeeklySummary } from "@/types";

export const ReportService = {
  async getDailyReports(): Promise<DailyReport[]> {
    const response = await api.get("/reports/daily");
    // API returns a single daily report; wrap in array for the UI
    return [response.data];
  },

  async getWeeklySummaries(): Promise<WeeklySummary[]> {
    const response = await api.get("/reports/weekly");
    return [response.data];
  },

  async getDashboardStats(videoId?: string): Promise<any> {
    const response = await api.get("/dashboard", { params: { video_id: videoId } });
    return response.data;
  },

  async exportCSV(date?: string): Promise<void> {
    const params: any = {};
    if (date) params.date_filter = date;
    const response = await api.get("/reports/export", {
      params,
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `attendance_report.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  },
};
