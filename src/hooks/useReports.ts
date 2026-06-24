import { useQuery } from "@tanstack/react-query";
import { ReportService } from "@/services/report.service";

export function useDailyReports() {
  return useQuery({
    queryKey: ["reports", "daily"],
    queryFn: () => ReportService.getDailyReports(),
  });
}

export function useWeeklySummaries() {
  return useQuery({
    queryKey: ["reports", "weekly"],
    queryFn: () => ReportService.getWeeklySummaries(),
  });
}
