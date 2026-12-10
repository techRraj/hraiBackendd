import { api } from "./client";
import type { Employee, Page } from "../types";

export const employeesApi = {
  list: (params: { page?: number; size?: number; q?: string } = {}) =>
    api.get<Page<Employee>>("/employees/", { params }).then((r) => r.data),

  get: (id: number) => api.get<Employee>(`/employees/${id}`).then((r) => r.data),

    overview: (id: number) => api.get(`/employees/${id}/overview`).then((r) => r.data),

  create: (payload: {
    email: string;
    password: string;
    first_name: string;
    last_name: string;
    job_title: string;
    hire_date: string;
    salary: number;
    department_id?: number | null;
    phone?: string;
    role?: string;
  }) => api.post<Employee>("/employees/", payload).then((r) => r.data),

  update: (id: number, payload: Partial<Employee>) =>
    api.patch<Employee>(`/employees/${id}`, payload).then((r) => r.data),

  remove: (id: number) => api.delete(`/employees/${id}`),
};