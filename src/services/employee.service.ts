import { api } from "./api";
import { mockEmployees } from "@/lib/mock-data";
import { Employee } from "@/types";

export const EmployeeService = {
  async getEmployees(videoId?: string): Promise<Employee[]> {
    const response = await api.get("/employees/", { params: { video_id: videoId } });
    return response.data.items;
  },

  async getEmployeeById(id: string): Promise<Employee> {
    const response = await api.get(`/employees/${id}`);
    return response.data;
  },
};
