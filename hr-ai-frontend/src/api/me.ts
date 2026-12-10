import { api } from "./client";
import type { Attendance, LeaveRequest, Payroll } from "../types";

export const meApi = {
  profile: () => api.get("/me/profile").then((r) => r.data),
  attendance: () => api.get<Attendance[]>("/me/attendance").then((r) => r.data),
  leave: () => api.get<LeaveRequest[]>("/me/leave").then((r) => r.data),
  payslips: () => api.get<Payroll[]>("/me/payslips").then((r) => r.data),

   leaveBalance: (year?: number) =>
    api.get<{ leave_type: string; year: number; entitled: number; used: number; remaining: number }[]>(
      "/me/leave/balance",
      { params: year ? { year } : {} },
    ).then((r) => r.data),
  cancelLeave: (id: number) => api.post(`/leave/${id}/cancel`).then((r) => r.data),

    changePassword: (current: string, next: string) =>
    api.post("/me/password", { current_password: current, new_password: next }),
};