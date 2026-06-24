import { useQuery } from "@tanstack/react-query";
import { EmployeeService } from "@/services/employee.service";

export function useEmployees(videoId?: string) {
  return useQuery({
    queryKey: ["employees", videoId],
    queryFn: () => EmployeeService.getEmployees(videoId),
  });
}

export function useEmployee(id: string) {
  return useQuery({
    queryKey: ["employee", id],
    queryFn: () => EmployeeService.getEmployeeById(id),
    enabled: !!id,
  });
}
