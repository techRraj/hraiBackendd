import { api } from "./client";
import type { Payroll } from "../types";

export const payrollApi = {
  listFor: (employeeId: number) =>
    api.get<Payroll[]>(`/payroll/employee/${employeeId}`).then((r) => r.data),
  create: (payload: {
    employee_id: number;
    year: number;
    month: number;
    base_salary: number;
    bonus: number;
    deductions: number;
  }) => api.post<Payroll>("/payroll/", payload).then((r) => r.data),
  markPaid: (id: number) =>
    api.post<Payroll>(`/payroll/${id}/mark-paid`).then((r) => r.data),
};