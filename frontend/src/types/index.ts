export type EmploymentType = "Full-time" | "Part-time" | "Contract" | "Intern";

export interface Employee {
  id: number;
  first_name: string;
  last_name: string;
  full_name: string;
  email: string;
  job_title: string;
  department: string;
  country: string;
  salary: number;
  currency: string;
  employment_type: EmploymentType;
  hire_date: string;
  years_of_experience: number | null;
  is_active: boolean;
  created_at: string;
  updated_at: string | null;
}

export interface EmployeeFormData {
  first_name: string;
  last_name: string;
  email: string;
  job_title: string;
  department: string;
  country: string;
  salary: number;
  currency: string;
  employment_type: EmploymentType;
  hire_date: string;
  years_of_experience?: number;
}

export interface PaginatedEmployees {
  items: Employee[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface CountryStats {
  country: string;
  headcount: number;
  min_salary: number;
  max_salary: number;
  avg_salary: number;
}

export interface JobTitleStats {
  job_title: string;
  country: string;
  headcount: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
}

export interface DepartmentStats {
  department: string;
  headcount: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
}

export interface OverviewStats {
  total_employees: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
  total_countries: number;
  total_departments: number;
}

export interface SalaryBand {
  range: string;
  count: number;
}

export interface TopEarner {
  id: number;
  full_name: string;
  job_title: string;
  department: string;
  country: string;
  salary: number;
  currency: string;
}

export interface EmploymentTypeStats {
  employment_type: string;
  headcount: number;
  avg_salary: number;
}

export interface EmployeeFilters {
  search?: string;
  country?: string;
  department?: string;
  employment_type?: string;
  page: number;
  limit: number;
}
