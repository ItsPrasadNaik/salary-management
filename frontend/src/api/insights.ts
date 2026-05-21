import client from "./client";
import type {
  OverviewStats,
  CountryStats,
  JobTitleStats,
  DepartmentStats,
  SalaryBand,
  TopEarner,
  EmploymentTypeStats,
} from "../types";

export const insightsApi = {
  overview: async (): Promise<OverviewStats> => {
    const { data } = await client.get<OverviewStats>("/insights/overview");
    return data;
  },

  byCountry: async (): Promise<CountryStats[]> => {
    const { data } = await client.get<CountryStats[]>("/insights/by-country");
    return data;
  },

  byCountryDetail: async (country: string): Promise<JobTitleStats[]> => {
    const { data } = await client.get<JobTitleStats[]>(
      `/insights/by-country/${encodeURIComponent(country)}`
    );
    return data;
  },

  byDepartment: async (): Promise<DepartmentStats[]> => {
    const { data } = await client.get<DepartmentStats[]>("/insights/by-department");
    return data;
  },

  topEarners: async (limit = 10): Promise<TopEarner[]> => {
    const { data } = await client.get<TopEarner[]>(`/insights/top-earners?limit=${limit}`);
    return data;
  },

  salaryDistribution: async (): Promise<SalaryBand[]> => {
    const { data } = await client.get<SalaryBand[]>("/insights/salary-distribution");
    return data;
  },

  byEmploymentType: async (): Promise<EmploymentTypeStats[]> => {
    const { data } = await client.get<EmploymentTypeStats[]>("/insights/by-employment-type");
    return data;
  },
};
