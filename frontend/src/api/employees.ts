import client from "./client";
import type {
  Employee,
  EmployeeFormData,
  PaginatedEmployees,
  EmployeeFilters,
} from "../types";

export const employeesApi = {
  list: async (filters: EmployeeFilters): Promise<PaginatedEmployees> => {
    const params: Record<string, string | number> = {
      page: filters.page,
      limit: filters.limit,
    };
    if (filters.search) params.search = filters.search;
    if (filters.country) params.country = filters.country;
    if (filters.department) params.department = filters.department;
    if (filters.employment_type) params.employment_type = filters.employment_type;

    const { data } = await client.get<PaginatedEmployees>("/employees", { params });
    return data;
  },

  get: async (id: number): Promise<Employee> => {
    const { data } = await client.get<Employee>(`/employees/${id}`);
    return data;
  },

  create: async (payload: EmployeeFormData): Promise<Employee> => {
    const { data } = await client.post<Employee>("/employees", payload);
    return data;
  },

  update: async (id: number, payload: Partial<EmployeeFormData>): Promise<Employee> => {
    const { data } = await client.put<Employee>(`/employees/${id}`, payload);
    return data;
  },

  remove: async (id: number): Promise<void> => {
    await client.delete(`/employees/${id}`);
  },

  countries: async (): Promise<string[]> => {
    const { data } = await client.get<string[]>("/employees/countries");
    return data;
  },

  departments: async (): Promise<string[]> => {
    const { data } = await client.get<string[]>("/employees/departments");
    return data;
  },

  jobTitles: async (): Promise<string[]> => {
    const { data } = await client.get<string[]>("/employees/job-titles");
    return data;
  },
};
