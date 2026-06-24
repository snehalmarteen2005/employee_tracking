import { useQuery } from "@tanstack/react-query";
import { mockDashboardStats } from "@/lib/mock-data";

export function useDashboardStats() {
  return useQuery({
    queryKey: ["dashboard", "stats"],
    // Placeholder until real endpoint exists
    queryFn: () => Promise.resolve(mockDashboardStats),
  });
}
