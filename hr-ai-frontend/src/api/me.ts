// src/api/me.ts
import { api } from "./client";

export interface LeaveRequest {
  id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  status: "pending" | "approved" | "rejected";
  reason?: string;
}

export interface PayslipRecord {
  id: number;
  year: number;
  month: number;
  base_salary: number;
  bonus: number;
  deductions: number;
  net_salary: number;
  status: "paid" | "pending";
}

export interface AttendanceRecord {
  id: number;
  work_date: string;
  check_in: string | null;
  check_out: string | null;
  status: "present" | "absent" | "late" | "leave";
}

export const meApi = {
  profile: () => api.get("/me/profile").then((r) => r.data),
  
  leaves: (): Promise<LeaveRequest[]> => 
    api.get("/me/leave").then((r) => r.data),
    
  payslips: (): Promise<PayslipRecord[]> => 
    api.get("/me/payslips").then((r) => r.data),
    
  attendance: (): Promise<AttendanceRecord[]> => 
    api.get("/me/attendance").then((r) => r.data),
};