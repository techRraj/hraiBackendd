// src/api/reports.ts
import { api } from "./client";

export interface DashboardKPI {
  scope: any;
  total_employees: number;
  total_departments: number;
  pending_leave: number;
  approved_leave_this_month: number;
  payroll_total_this_month: number;
  attendance_present_today: number;
  attendance_absent_today: number;
}

export interface DepartmentSalary {
  department_id: number | null;
  department_name: string;
  employee_count: number;
  total_salary: number;
  average_salary: number;
}

export interface AttendanceSummary {
  employee_id: number;
  employee_name: string;
  employee_code: string;
  present: number;
  absent: number;
  late: number;
  leave: number;
  total_days: number;
}

export const reportsApi = {
  // ✅ Ensure this matches the backend route: /api/v1/reports/dashboard
  dashboard: () => api.get<DashboardKPI>("/reports/dashboard").then((r) => r.data),
  
  // ✅ Ensure this matches: /api/v1/reports/departments/salary
  departmentSalary: () => api.get<DepartmentSalary[]>("/reports/departments/salary").then((r) => r.data),
  
  attendanceMonthly: (year: number, month: number) =>
    api.get<AttendanceSummary[]>("/reports/attendance/monthly", { params: { year, month } }).then((r) => r.data),
};