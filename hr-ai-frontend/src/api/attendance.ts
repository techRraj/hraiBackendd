import { api } from "./client";
import type { Attendance } from "../types";

export const attendanceApi = {
  listFor: (employeeId: number) =>
    api.get<Attendance[]>(`/attendance/employee/${employeeId}`).then((r) => r.data),
  create: (payload: {
    employee_id: number;
    work_date: string;
    check_in?: string | null;
    check_out?: string | null;
    status?: string;
    note?: string | null;
  }) => api.post<Attendance>("/attendance/", payload).then((r) => r.data),
};