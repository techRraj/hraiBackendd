export type Role = "admin" | "hr" | "manager" | "employee";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface Department {
  id: number;
  name: string;
  description?: string | null;
  manager_id?: number | null;
}

export interface Employee {
  id: number;
  user_id: number;
  employee_code: string;
  first_name: string;
  last_name: string;
  job_title: string;
  department_id?: number | null;
  hire_date: string;
  salary: string;
  phone?: string | null;
}

export interface Attendance {
  id: number;
  employee_id: number;
  work_date: string;
  check_in?: string | null;
  check_out?: string | null;
  status: string;
  note?: string | null;
}

export type LeaveStatus = "pending" | "approved" | "rejected" | "cancelled";

export interface LeaveRequest {
  id: number;
  employee_id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  reason?: string | null;
  status: LeaveStatus;
  decision_note?: string | null;
}

export interface Payroll {
  id: number;
  employee_id: number;
  year: number;
  month: number;
  base_salary: string;
  bonus: string;
  deductions: string;
  net_salary: string;
  status: string;
}

export interface Job {
  id: number;
  title: string;
  description: string;
  location?: string | null;
  department_id?: number | null;
  is_open: boolean;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}